#!/usr/bin/env python3
"""Il lotto R5 delle reazioni (onda 4 dell'analisi del 22/12/2026: gli altri cinque compagni ai santuari delle loro
virtu', e quattro momenti della seconda meta' del gioco su cui l'originale tace), in mappa/web/dati/reazioni.json: le
righe dei listati di mod/converse e le battute italiane di traduzione/dialoghi.po. I testi e le condizioni li possiede
il sito (comune.py dice la regola; LEGGIMI.md come si lancia); il modo di leggere i listati e' quello di dati_r4.py.

  dati_r5.py             dice che cosa cambierebbe (nessuna scrittura; esce con 1 se c'e' da scrivere)
  dati_r5.py --scrivi    scrive reazioni.json
  dati_r5.py --web DIR   un'altra copia del sito
"""
import argparse
import sys

import comune
import dati_r4

LIST = {33: 'A033_Mariah', 7: 'A007_Geoffrey', 62: 'A062_Jaana', 67: 'A067_Julia', 97: 'A097_Katrina', 6: 'A006_Nystul',
        3: 'A003_Shamino', 2: 'A002_Dupre', 4: 'A004_Iolo'}
NOMI = {33: 'Mariah', 7: 'Geoffrey', 62: 'Jaana', 67: 'Julia', 97: 'Katrina', 6: 'Nystul', 3: 'Shamino', 2: 'Dupre',
        4: 'Iolo'}
V = [
 dict(id='R49', npc=33, bit=3, tipo='impresa', passo='santuari/santuario_0',
      argomento='del Santuario dell\'Onestà',
      riassunto='Mariah, la studiosa, parla dell\'Onestà dopo la vostra meditazione al suo santuario.',
      diario='Mariah parla dell\'Onestà: per chi studia, è saper dire «non lo so».'),
 dict(id='R50', npc=7, bit=5, tipo='impresa', passo='santuari/santuario_2',
      argomento='del Santuario del Valore',
      riassunto='Geoffrey, il guerriero, parla del Valore dopo la vostra meditazione al suo santuario.',
      diario='Geoffrey parla del Valore, e della paura che non gli è mai passata.'),
 dict(id='R51', npc=62, bit=1, tipo='impresa', passo='santuari/santuario_3',
      argomento='del Santuario della Giustizia',
      riassunto='Jaana, la guaritrice, parla della Giustizia dopo la vostra meditazione al suo santuario.',
      diario='Jaana parla della Giustizia: le stesse cure per il lupo e per l\'agnello.'),
 dict(id='R52', npc=67, bit=2, tipo='impresa', passo='santuari/santuario_4',
      argomento='del Santuario del Sacrificio',
      riassunto='Julia, l\'artigiana, parla del Sacrificio dopo la vostra meditazione al suo santuario.',
      diario='Julia parla del Sacrificio: gli strumenti migliori non se li è mai tenuti.'),
 dict(id='R53', npc=97, bit=1, tipo='impresa', passo='santuari/santuario_7',
      argomento='del Santuario dell\'Umiltà',
      riassunto='Katrina, la pastora, parla dell\'Umiltà dopo la vostra meditazione al suo santuario.',
      diario='Katrina racconta le due volte in cui non arrivò al Santuario dell\'Umiltà.'),
 dict(id='R54', npc=6, bit=3, tipo='impresa', passo='cubo_ciclopi/cubo',
      argomento='del Cubo del Vortice',
      riassunto='Nystul si accorge del Cubo del Vortice che la compagnia porta con sé.',
      diario='Nystul sente i suoi incantesimi attirati dal Cubo del Vortice.'),
 dict(id='R55', npc=3, bit=5, tipo='impresa', passo='lenti/lente_britannia',
      argomento='delle due lenti',
      riassunto='Shamino guarda insieme la lente dei gargoyle e quella degli umani.',
      diario='Shamino vede nelle due lenti ciò che i due popoli potevano dirsi prima.'),
 dict(id='R56', npc=2, bit=5, tipo='impresa', passo='terra_gargoyle/amuleto',
      argomento='dell\'Amuleto della Sottomissione',
      riassunto='Dupre dice la sua sull\'Amuleto della Sottomissione, che avrebbe creduto una trappola.',
      diario='Dupre ha combattuto draghi, ma non sa se avrebbe il coraggio di arrendersi.'),
 dict(id='R57', npc=4, bit=6, tipo='impresa', passo='mongolfiera/montata',
      argomento='della mongolfiera',
      riassunto='Iolo dice la sua sulla mongolfiera, e pensa a come si torna giù.',
      diario='Iolo conosce canzoni sulle mongolfiere, ma lassù preferisce tenersi a qualcosa.'),
]


def voci():
    return dati_r4.voci(V, LIST, NOMI, 'R5')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--scrivi', action='store_true', help='scrive reazioni.json')
    ap.add_argument('--web', default=comune.WEB, help='il sito (dati/)')
    a = ap.parse_args()
    return comune.concludi({'reazioni.json': {'reazioni': voci()}}, a.web, a.scrivi)


if __name__ == '__main__':
    sys.exit(main())
