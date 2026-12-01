#!/usr/bin/env python3
"""Prova F7 (motore.md): quanto stato cambia fra due SAVEGAME originale, per zona di OBJLIST e per blocco.
Zone da N:save/obj_list.h, N:actors/actor_manager.cpp (ActorManager::load) e banco.py (costanti O_*)."""
import os, sys
ZONE = [  # (inizio, fine esclusa, nome, di chi e' di solito)
 (0x000,0x100,'bit degli oggetti-attore','mondo'), (0x100,0x400,'posizioni attori (3 byte)','mondo/compagnia'),
 (0x400,0x600,'oggetto e fotogramma attori','mondo'), (0x600,0x800,'(non letto da Nuvie)','?'),
 (0x800,0x900,'stato attori (compagnia, morto...)','mondo/compagnia'), (0x900,0xc00,'FOR DES INT','compagnia'),
 (0xc00,0xe00,'esperienza (2 byte)','compagnia'), (0xe00,0xf00,'punti ferita','mondo/compagnia'),
 (0xf00,0xfe0,'nomi della compagnia','giocatore'), (0xfe0,0xff1,'elenco e numero della compagnia','giocatore'),
 (0xff1,0x10f1,'livello','compagnia'), (0x10f1,0x11f1,'(0x10f1: altro degli attori)','?'),
 (0x11f1,0x12f1,'lavoro (worktype)','mondo'), (0x12f1,0x13f1,'modo di combattimento','compagnia'),
 (0x13f1,0x14f1,'punti magia','compagnia'), (0x14f1,0x15f1,'punti di movimento','mondo'),
 (0x15f1,0x17f1,'oggetto di base','mondo'), (0x17f1,0x18f1,'flag di dialogo (256 PNG)','mondo+giocatore'),
 (0x18f1,0x19f1,'(0x18f1, rifatto dall'originale salvando)','?'), (0x19f1,0x1af1,'flag di movimento','mondo'),
 (0x1af1,0x1bf1,'(0x1af1)','?'), (0x1bf1,0x1bf3,'missione, riposo','giocatore'),
 (0x1bf3,0x1bf9,'ora e data','mondo?'), (0x1bf9,0x1bfa,'karma','giocatore'), (0x1bfa,0x1bfb,'vento','mondo'),
 (0x1bfb,0x1c03,'(coda)','?'), (0x1c03,0x1c12,'timer degli incantesimi','giocatore'),
 (0x1c12,0x1c17,'eclissi e altro','mondo'), (0x1c17,0x1c1b,'alcol e altro','giocatore'),
 (0x1c1b,0x1c4f,'pietre lunari e altro','mondo'), (0x1c4f,0x1c50,'lingua gargoyle (DOS)','giocatore'),
 (0x1c50,0x1c69,'(coda)','?'), (0x1c69,0x1c73,'combattimento, solo, barra, sesso','giocatore'),
]
def leggi(d):
    return {f: open(os.path.join(d,f),'rb').read() for f in sorted(os.listdir(d))}
a, b = leggi(sys.argv[1]), leggi(sys.argv[2])
oa, ob = a['OBJLIST'], b['OBJLIST']
n = min(len(oa), len(ob), 0x1c73)
print(f"OBJLIST: {len(oa)} e {len(ob)} byte; confronto i primi {n} (0x1c73, quanti ne scrive l'originale)")
tot = 0
for i0, i1, nome, chi in ZONE:
    c = [i for i in range(i0, min(i1, n)) if oa[i] != ob[i]]
    tot += len(c)
    if c:
        extra = ''
        if i0 == 0x17f1: extra = ' PNG: ' + ','.join(str(i-0x17f1) for i in c)
        if i0 in (0x100,):
            att = sorted({(i-0x100)//3 for i in c}); extra = f' attori spostati: {len(att)}'
        if i0 == 0x11f1: extra = f' attori: {len(c)}'
        print(f"  {i0:#06x}-{i1-1:#06x} {nome:38s} [{chi}]: {len(c)} byte{extra}")
print(f"  totale byte cambiati in OBJLIST: {tot}")
blk = [f for f in a if f.startswith('OBJBLK')]
cambiati = [f for f in blk if a[f] != b.get(f)]
print(f"OBJBLK: {len(cambiati)} su {len(blk)} cambiati: {' '.join(cambiati)}")
for f in cambiati:
    na = int.from_bytes(a[f][:2],'little'); nb = int.from_bytes(b[f][:2],'little')
    print(f"    {f}: oggetti {na} -> {nb}")
