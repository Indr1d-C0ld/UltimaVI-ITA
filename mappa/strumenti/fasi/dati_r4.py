#!/usr/bin/env python3
"""Il lotto R4 delle reazioni (onda 2 dell'audit del 15/12/2026: la seconda meta' del gioco), in
mappa/web/dati/reazioni.json: le righe dei listati di mod/converse e le battute italiane di traduzione/dialoghi.po.
Dall'onda 3 (22/12/2026) sta nel repository e riscrive nel sito solo le fonti (e le battute): testi e condizioni li
possiede il sito (comune.py dice la regola; LEGGIMI.md come si lancia).

  dati_r4.py             dice che cosa cambierebbe (nessuna scrittura; esce con 1 se c'e' da scrivere)
  dati_r4.py --scrivi    scrive reazioni.json
  dati_r4.py --web DIR   un'altra copia del sito
"""
import argparse
import json
import os
import re
import sys

import comune
from comune import PROGETTO as R
import u6po            # noqa: E402

LIST = {5: 'A005_Lord_British', 6: 'A006_Nystul', 7: 'A007_Geoffrey', 2: 'A002_Dupre', 3: 'A003_Shamino',
        4: 'A004_Iolo', 33: 'A033_Mariah', 124: 'B025_Gertan', 169: 'B070_Valkadesh', 170: 'B071_Lensmaker'}
NOMI = {5: 'Lord British', 6: 'Nystul', 7: 'Geoffrey', 2: 'Dupre', 3: 'Shamino', 4: 'Iolo', 33: 'Mariah',
        124: 'Gertan', 169: 'Valkadesh', 170: 'Fabbricante di lenti'}
V = [
 dict(id='R34', npc=5, bit=4, tipo='impresa', passo='libro_profezie/traduzione',
      argomento='della profezia del Falso Profeta',
      riassunto='Lord British viene a sapere della profezia che ti chiama Falso Profeta, e non ti crede malvagio.',
      diario='Lord British sa della profezia dei gargoyle, e non dubita di te.'),
 dict(id='R40', npc=5, bit=6, tipo='impresa', passo='sacra_missione/mantra',
      argomento='della sacra missione',
      riassunto='Lord British riconosce in te lo sguardo di chi ha cominciato la sacra missione.',
      diario='Lord British ti benedice per la sacra missione.'),
 dict(id='R35', npc=6, bit=2, tipo='impresa', passo='libro_profezie/traduzione',
      argomento='della profezia letta da Mariah',
      riassunto='Nystul viene a sapere che Mariah ha letto la profezia, e ti mette in guardia.',
      diario='Nystul ti mette in guardia: un popolo spaventato è un popolo pericoloso.'),
 dict(id='R36', npc=7, bit=4, tipo='impresa', passo='libro_profezie/traduzione',
      argomento='della profezia che vuole la tua morte',
      riassunto='Geoffrey viene a sapere della profezia dei gargoyle e si schiera con te.',
      diario='Geoffrey sa della profezia: chi vuole la tua vita dovrà vedersela con lui.'),
 dict(id='R37', npc=4, bit=3, tipo='impresa', passo='libro_profezie/traduzione',
      argomento='della profezia del Falso Profeta',
      riassunto='Iolo commenta la profezia che ti dà la parte del cattivo.',
      diario='Iolo scriverà la versione vera della profezia.'),
 dict(id='R41', npc=4, bit=4, tipo='impresa', passo='santuari/santuario_1',
      argomento='del Santuario della Compassione',
      riassunto='Iolo, il bardo, parla della Compassione dopo la tua meditazione al suo santuario.',
      diario='Iolo parla della Compassione, la virtù del bardo.'),
 dict(id='R44', npc=4, bit=5, tipo='impresa', passo='troppo_tardi/statue',
      argomento='delle tre statue delle catacombe',
      riassunto='Iolo ripensa ai vecchi nemici dell\'Avatar dopo che hai ascoltato le tre statue delle catacombe.',
      diario='Iolo dovrà riscrivere le sue canzoni su Mondain, Minax ed Exodus.'),
 dict(id='R38', npc=3, bit=3, tipo='impresa', passo='libro_profezie/traduzione',
      argomento='della profezia dei gargoyle',
      riassunto='Shamino prova a guardare la profezia con gli occhi dei gargoyle.',
      diario='Shamino vorrebbe capire i gargoyle prima di doverli combattere.'),
 dict(id='R43', npc=3, bit=4, tipo='impresa', passo='santuari/santuario_6',
      argomento='del Santuario della Spiritualità',
      riassunto='Shamino, il ramingo, parla della Spiritualità dopo la tua meditazione al suo santuario.',
      diario='Shamino dorme meglio da quando hai meditato al Santuario della Spiritualità.'),
 dict(id='R39', npc=2, bit=3, tipo='impresa', passo='libro_profezie/traduzione',
      argomento='del sacrificio del falso profeta',
      riassunto='Dupre scherza sulla profezia, ma non lascerà che ti sacrifichino.',
      diario='Dupre proporrebbe ai gargoyle un cinghiale arrosto al posto tuo.'),
 dict(id='R42', npc=2, bit=4, tipo='impresa', passo='santuari/santuario_5',
      argomento='del Santuario dell\'Onore',
      riassunto='Dupre, il paladino, parla dell\'Onore dopo la tua meditazione al suo santuario.',
      diario='Dupre parla dell\'Onore, la prima lezione che gli hanno insegnato.'),
 dict(id='R45', npc=33, bit=2, tipo='impresa', passo='libro_profezie/sin_vraal',
      argomento='di Sin\'Vraal',
      riassunto='Mariah viene a sapere che hai trovato Sin\'Vraal, il gargoyle del deserto.',
      diario='Mariah offrirebbe a Sin\'Vraal una sedia accanto alla sua, al Lycaeum.'),
 dict(id='R46', npc=169, bit=1, tipo='compagnia', passo='terra_gargoyle/beh_lem',
      argomento='di suo figlio Beh Lem',
      riassunto='Valkadesh vede suo figlio Beh Lem nella tua compagnia.',
      diario='Valkadesh ti affida suo figlio Beh Lem.'),
 dict(id='R47', npc=170, bit=3, tipo='impresa', passo='lenti/lente_britannia',
      argomento='della Lente di Britannia',
      riassunto='Il Fabbricante di lenti giudica la lente fatta da mani umane.',
      diario='Il Fabbricante di lenti trova la Lente di Britannia rozza, ma precisa.'),
 dict(id='R48', npc=124, bit=2, tipo='impresa', passo=None, missione='pietre_lunari',
      argomento='della pietra lunare',
      riassunto='Gertan riconosce la pietra lunare che non riuscì a raggiungere sul santuario.',
      diario='Gertan vede la pietra lunare che non riuscì a raggiungere.'),
]
po = {(c, m): e for (c, m), e in u6po.read(R + '/traduzione/dialoghi.po').items()}

def blocco(npc, bit, listati=LIST):
    path = 'mod/converse/%s.u6s' % listati[npc]
    righe = open(R + '/' + path, encoding='latin-1').read().split('\n')
    setf = [i for i, l in enumerate(righe, 1) if re.match(r'\s*SETF d3:235 EVAL d3:%d EVAL\s*$' % bit, l)]
    assert len(setf) == 1, (npc, bit, setf)
    k = setf[0]
    a = max(i for i in range(1, k) if righe[i - 1].lstrip().startswith('IF ') and 'd3:235 d3:%d FLAG' % bit in righe[i - 1])
    b = min(i for i in range(k, len(righe) + 1) if righe[i - 1].strip() == 'ENDIF')
    testo = [l for l in righe[a - 1:b] if l.lstrip().startswith('TEXT ')]
    assert len(testo) == 1
    msgid = testo[0].strip()[5:]
    msgid = json.loads(msgid)  # il testo del listato e' una stringa con gli stessi escape
    uscita = righe[b - 2].strip()
    chiude = 'JUMP ' + uscita.split()[1] if uscita.startswith('JUMP') else ('BYE' if uscita == 'BYE' else None)
    return path, a, b, k, msgid, chiude

def battuta(it):
    s = it.replace('$P', 'Avatar').replace(', $G', '')
    s = re.sub(r'\s*\n\s*\*\s*\n\s*|\*\s*\n\s*\n|\s*\n+\s*', ' ', s.replace('*\n\n', ' ')).replace('*', ' ')
    return ' '.join(s.split())

def voci(piano=V, listati=LIST, nomi=NOMI, lotto='R4'):
    """Le voci di un lotto coi listati e con dialoghi.po di oggi (dati_r5.py la chiama col suo piano)."""
    fuori = []
    for v in piano:
        path, a, b, k, msgid, chiude = blocco(v['npc'], v['bit'], listati)
        ctxt = listati[v['npc']]
        it = po[(ctxt, msgid)].msgstr
        assert it, (v['id'], 'non tradotta')
        r = {'id': v['id'], 'npc': v['npc'], 'nome': nomi[v['npc']], 'bit': v['bit'], 'lotto': lotto, 'tipo': v['tipo'],
             'stato_di': 'giocatore', 'passo': v['passo']}
        if v.get('missione'):
            r['missione'] = v['missione']
        r.update(argomento=v['argomento'], riassunto=v['riassunto'], diario=v['diario'], battuta=battuta(it))
        r['fonte'] = '%s:%d-%d (IF condizione e guardia «già detto»; SETF %d a :%d%s)' % (
            path, a, b, v['bit'], k, '; ' + chiude if chiude else '')
        fuori.append(r)
    return fuori


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--scrivi', action='store_true', help='scrive reazioni.json')
    ap.add_argument('--web', default=comune.WEB, help='il sito (dati/)')
    a = ap.parse_args()
    return comune.concludi({'reazioni.json': {'reazioni': voci()}}, a.web, a.scrivi)


if __name__ == '__main__':
    sys.exit(main())
