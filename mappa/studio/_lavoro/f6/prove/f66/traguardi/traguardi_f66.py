#!/usr/bin/env python3
"""F6.6, i traguardi delle botteghe (PROGETTO_F6.md §3.8, D41 a; botteghe.md §12): le nove voci di
mappa/web/dati/traguardi_nuovi.json, scritte da qui perche' si possano rifare e rileggere.

Le voci vanno subito dopo l'ultima del §7 di traguardi_verificati.md (mantello_di_tempesta), con la fonte
«traguardi_verificati.md §7.1»: lo script toglie prima le voci con quella fonte, quindi rifarlo non cambia nulla. Il
file si riscrive come lo scrive json.dump(indent=1, ensure_ascii=False), che e' gia' il suo formato (un giro di lettura
e scrittura lo lascia identico al byte).

Uso: traguardi_f66.py              stampa che cosa cambierebbe (niente scritto)
     traguardi_f66.py --scrivi     riscrive mappa/web/dati/traguardi_nuovi.json
     traguardi_f66.py --file F     lavora su un altro file (una copia)
"""
import json
import os
import shutil
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
PROGETTO = os.path.abspath(os.path.join(QUI, *['..'] * 7))
FILE = os.path.join(PROGETTO, 'mappa', 'web', 'dati', 'traguardi_nuovi.json')
FONTE = 'traguardi_verificati.md §7.1'
DOPO = 'mantello_di_tempesta'

# chi commercia, dai listati e dalla ricerca (botteghe.md §6; verifica_condizioni.py qui accanto lo riprova con
# tools/u6interp.py e aggregati.contributi())
ARMAIOLI = [18, 44, 57, 71, 79, 120, 152]                  # Max, Nomaan, Utomo, James, Brandon, Enrik, Gherick
TAVERNE = [15, 38, 51, 56, 77, 96, 110, 118, 154]          # Anya, Rob, Arvin, Andrea, Lawrence, Dunbar, Dr Cat, Shawn, Amanda
MAGHI = [36, 58, 88, 128]                                  # Xiao, Nicodemus, Horance, Rudyom
LOCANDE = [17, 52, 74, 83, 109, 119]                       # Peyton, Martin, Doris, Gideon, Timothy, Petroph
OFFERTE = [180, 163, 135]                                  # Mandrake, Finn, Kador
LANA = [20, 95, 103]                                       # Fyodor, Charlotte, Arbeth: comprano la lana (190)
BUDO = 115
BOTTEGAI_BRITAIN = [15, 16, 17, 18, 20, 22, 23, 25, 26, 27, 28, 29, 30]   # chi vende o compra a Britain (non Finn e Mandrake)
ATTO = 149


def conteggio(metrica, png, minimo=1):
    return {'tipo': 'conteggio', 'metrica': metrica, 'k1': png, 'min': minimo}


def tutte(di):
    return {'tipo': 'tutte', 'di': di}


def flag(npc, bit):
    return {'tipo': 'flag', 'npc': npc, 'bit': bit}


def voce(id_, titolo, descrizione, condizione, tessera, motore, gruppo, segreto=False, spoiler=0):
    return {'id': id_, 'titolo': titolo, 'descrizione': descrizione, 'condizione': condizione, 'segreto': segreto,
            'spoiler': spoiler, 'categoria': 'economia', 'tessera': tessera, 'motore': motore, 'gruppo': gruppo,
            'sospeso': False, 'carriera': False, 'fonte': FONTE}


TRAGUARDI = [
    voce('ogni_armaiolo', 'Cliente di ogni armaiolo',
         "Compra qualcosa da ognuno dei sette armaioli di Britannia: Max a Britain, Nomaan a Jhelom, Utomo a Yew, James a "
         "Minoc, Brandon a Trinsic, Enrik a Buccaneer's Den e Gherick a Serpent's Hold.",
         tutte([conteggio('acquisti', p) for p in ARMAIOLI]), 554, 'SVM', 5),
    voce('ogni_taverna', 'Un boccale in ogni taverna',
         "Compra da bere o da mangiare in ognuna delle nove taverne di Britannia: da Anya a Britain, Rob a Moonglow, "
         "Arvin a Jhelom, Andrea a Yew, Lawrence a Trinsic, Dunbar a New Magincia, Dr Cat a Paws, Shawn a Buccaneer's "
         "Den e Amanda a Serpent's Hold.",
         tutte([conteggio('acquisti', p) for p in TAVERNE]), 772, 'SVM', 5),
    voce('quattro_maestri', 'Quattro maestri di magia',
         "Compra qualcosa, un incantesimo o dei reagenti, da ognuno dei quattro maghi che vendono incantesimi: Xiao alle "
         "Cripte, a nord del Lycaeum, Nicodemus vicino a Despise, Horance a Skara Brae e Rudyom a Cove.",
         tutte([conteggio('acquisti', p) for p in MAGHI]), 1577, 'SVM', 5),
    voce('ogni_locanda', 'Un letto in ogni locanda',
         "Passa una notte in ognuna delle sei locande di Britannia: da Peyton a Britain, Martin a Jhelom, Doris a Minoc, "
         "Gideon a Skara Brae, Timothy a Paws e Petroph a Buccaneer's Den.",
         tutte([conteggio('locande', p) for p in LOCANDE]), 684, 'SVM', 5),
    voce('mecenate', 'Mecenate di strada',
         "Dona, in tutto, cento monete a chi te le chiede per strada: al bardo Mandrake, al mendicante Finn e a Kador, "
         "il cane con la ciotola.",
         conteggio('oro_speso', OFFERTE, 100), 1705, 'SVM', 5),
    voce('mercante_di_lana', 'Mercante di lana',
         "Vendi dieci balle di lana a chi la fila o la tesse: Fyodor a Britain, Charlotte a New Magincia e Arbeth a Paws.",
         conteggio('vendite', LANA, 10), 1609, 'SVM', 5, segreto=True, spoiler=2),
    # D41 (a), come deciso: il solo bit 7 di Budo, nell'originale e in ScummVM. Ripete «Collega di gilda» del catalogo
    # (collega_di_gilda, segreto) e il passo gilda_ladri/membro, e la D41 (a) lo accetta. Correzione del collaudo
    # (9/10/2026, sera): la condizione con l'acquisto da Budo scattava anche con una compera a prezzo pieno fatta prima
    # di entrare nella gilda, e allora insieme a collega_di_gilda; il titolo prometteva uno sconto mai avuto
    voce('socio_della_gilda', 'Lo sconto dei soci',
         "Entra nella gilda dei ladri: da socio, Budo ti fa lo sconto su tutte le sue merci.",
         flag(BUDO, 7), 574, 'DOS+SVM', 1, spoiler=1),
    voce('mercato_di_britain', 'Il mercato di Britain',
         "Fai conoscenza con i tredici bottegai di Britain, dalla taverna di Anya alla zecca di Terri.",
         tutte([flag(p, 0) for p in BOTTEGAI_BRITAIN]), 656, 'DOS+SVM', 1),
    voce('flotta_di_britannia', 'La flotta di Britannia',
         "Possiedi gli atti di proprietà di quattro imbarcazioni.",
         {'tipo': 'quantita', 'obj': ATTO, 'min': 4}, 989, 'DOS1+SVM', 2),
]


def con_f66(nuovi):
    """La lista con le voci della F6.6 al loro posto (e senza quelle che c'erano gia', con la stessa fonte)."""
    resto = [t for t in nuovi if t.get('fonte') != FONTE]
    ids = [t['id'] for t in resto]
    i = ids.index(DOPO) + 1
    return resto[:i] + [dict(t) for t in TRAGUARDI] + resto[i:]


def main():
    f = FILE
    if '--file' in sys.argv:
        f = os.path.abspath(sys.argv[sys.argv.index('--file') + 1])
    testo = open(f, encoding='utf-8').read()
    nuovi = json.loads(testo)
    dopo = con_f66(nuovi)
    out = json.dumps(dopo, ensure_ascii=False, indent=1) + '\n'
    prima = {t['id'] for t in nuovi}
    print('%s: %d voci prima, %d dopo; voci della F6.6: %s' % (f, len(nuovi), len(dopo),
                                                              ', '.join(t['id'] for t in TRAGUARDI)))
    print('  gia\' presenti prima: %s' % (', '.join(sorted(prima & {t['id'] for t in TRAGUARDI})) or 'nessuna'))
    if out == testo:
        print('  nessun cambiamento')
        return 0
    if '--scrivi' in sys.argv:
        tmp = f + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as g:
            g.write(out)
        shutil.copymode(f, tmp)
        os.replace(tmp, f)
        print('  scritto')
    else:
        print('  (con --scrivi lo riscriverebbe)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
