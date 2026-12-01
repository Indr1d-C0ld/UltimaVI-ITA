#!/usr/bin/env python3
"""F6.5, consegne, Charlotte e Mortude (dialoghi-a): scrive gli scenari del banco di prova in scenari/.

Uno scenario per caso: l'oggetto nello zaino (inventario principale) di Dupre, nella sua borsa, in una borsa dentro la
borsa (lo scenario mette l'oggetto nella borsa; prepara_f65a.py --annida lo sposta in una borsa nuova dentro quella),
indossato o impugnato dall'Avatar (mantello e scudo), e senza l'oggetto. Il personaggio sta al posto e col lavoro
della sua agenda, la compagnia accanto, come negli scenari consegna_* di f6/prove/banco/scenari/ (da cui vengono
ora e posizioni). Charlotte alle 11 (lavoro 144, la bottega aperta), Mortude alle 10.

    python3 scenari_f65a.py          riscrive scenari/*.json
"""
import json
import os

QUI = os.path.dirname(os.path.abspath(__file__))
PER = 'F6.5 (mappa/studio/PROGETTO_F6.md par. 3.7; D31, D33, D34): consegne, Charlotte, Mortude'

BASE = {
    'sandy': dict(ora='10:00', compagnia={'pos': [423, 729, 0]}, png=[{'attore': 'Sandy'}], obj=417, unico=False,
                  chi='Sandy (75), l\'uovo di drago (417); Trinsic alle 10'),
    'eph': dict(ora='16:00', compagnia={'pos': [954, 404, 0]}, png=[{'attore': 'Ephemerides'}], obj=396, unico=True,
                chi='Ephemerides (35), la Lente gargoyle (396); Lycaeum alle 16'),
    'prid': dict(ora='10:00', compagnia={'pos': [234, 184, 0]}, png=[{'attore': 'Pridgarm'}], obj=64, qualita=11,
                 unico=True, bit={'Pridgarm': [0, 2]},
                 chi='Pridgarm (61), la chiave della cella (64, qualita\' 11), col bit 2 (chiave prestata); Yew alle 10'),
    'homer': dict(ora='10:00', compagnia={'pos': [572, 610, 0]}, png=[{'attore': 'Homer'}], obj=81, unico=True,
                  bit={'Homer': [0, 5]},
                  chi='Homer (116), il mantello di tempesta (81), col patto fatto (bit 5: L003); Buccaneer\'s Den alle 10'),
    'morch': dict(ora='10:00', compagnia={'pos': [593, 934, 0]}, png=[{'attore': 'Morchella'}], obj=16, unico=True,
                  chi='Morchella (156), lo scudo magico del Serpente (16); Buccaneer\'s Den alle 10'),
}
CASI = {
    'zaino': ('nell\'inventario principale di Dupre', {'a': 'Dupre', 'dove': 'zaino'}),
    'borsa': ('nella borsa di Dupre', {'a': 'Dupre', 'dove': 'borsa'}),
    'borsa2': ('nella borsa di Dupre; prepara_f65a.py --annida lo sposta in una borsa nuova dentro quella',
               {'a': 'Dupre', 'dove': 'borsa'}),
    'pronto': ('indossato o impugnato dall\'Avatar (ha una mano libera e niente sul corpo)',
               {'a': 'Avatar', 'dove': 'pronto'}),
    'senza': ('senza l\'oggetto nella compagnia', None),
}
QUALI = {'sandy': ('zaino', 'borsa', 'borsa2', 'senza'), 'eph': ('zaino', 'borsa', 'borsa2', 'senza'),
         'prid': ('zaino', 'borsa', 'borsa2', 'senza'), 'homer': ('zaino', 'borsa', 'borsa2', 'pronto', 'senza'),
         'morch': ('zaino', 'borsa', 'borsa2', 'pronto', 'senza')}


def scenario(chi, caso):
    b = BASE[chi]
    testo, dove = CASI[caso]
    sc = {'descrizione': '%s: %s' % (b['chi'], testo), 'per': [PER], 'ora': b['ora'],
          'compagnia': b['compagnia'], 'png': b['png']}
    if b.get('bit'):
        sc['bit'] = b['bit']
    if dove:
        o = dict({'obj': b['obj']}, **dove)
        if 'qualita' in b:
            o['qualita'] = b['qualita']
        if b['unico']:
            o['unico'] = True
        sc['oggetti'] = [o]
    elif b['unico']:
        # senza: la copia del mondo resta dov'e' (nessuna nella compagnia)
        pass
    return sc


def tutti():
    out = {}
    for chi, casi in QUALI.items():
        for caso in casi:
            out['f65a_%s_%s' % (chi, caso)] = scenario(chi, caso)
    # Ephemerides, il seguito: la lente nella borsa di Dupre e una spada di vetro (48) all'Avatar; dopo la consegna,
    # la conversazione dopo va a L003 (bit 7, spada, niente bit 6) e lui ridà la lente col GIVE dal proprio zaino
    sc = scenario('eph', 'borsa')
    sc['descrizione'] = BASE['eph']['chi'] + ': la lente nella borsa di Dupre e una spada di vetro (48) all\'Avatar'
    sc['oggetti'].append({'obj': 48, 'a': 'Avatar', 'dove': 'zaino'})
    out['f65a_eph_spada'] = sc
    # il seguito da solo, per ScummVM (dove alle 16 Ephemerides gironzola, lavoro 143, e dopo la prima conversazione non
    # e' piu' accanto): il bit 7 acceso, la lente nello zaino di Ephemerides, come la lascia la consegna, e la spada
    # all'Avatar; la conversazione va subito a L003
    sc = scenario('eph', 'senza')
    sc['descrizione'] = BASE['eph']['chi'] + ': il seguito, bit 7, la lente a Ephemerides, una spada di vetro all\'Avatar'
    sc['bit'] = {'Ephemerides': [7]}
    sc['oggetti'] = [{'obj': 396, 'unico': True, 'a': 'Ephemerides', 'dove': 'zaino'},
                     {'obj': 48, 'a': 'Avatar', 'dove': 'zaino'}]
    out['f65a_eph_seguito'] = sc
    # Pridgarm con due chiavi: la 64/13 (quella di Papa', tolta dal suo posto) nello zaino di Dupre e la 64/11 nella
    # sua borsa. Nell'originale DELETE e OBJINPARTY confrontano la qualita' (A bis); in ScummVM solo con la D52
    sc = scenario('prid', 'borsa')
    sc['descrizione'] = BASE['prid']['chi'] + ': la 64/13 nello zaino di Dupre e la 64/11 nella sua borsa'
    sc['oggetti'].insert(0, {'obj': 64, 'qualita': 13, 'unico': True, 'a': 'Dupre', 'dove': 'zaino'})
    out['f65a_prid_due'] = sc
    # Charlotte (95) alle 11, in bottega (lavoro 144), a New Magincia
    ch = {'ora': '11:00', 'compagnia': {'pos': [742, 669, 0]}, 'png': [{'attore': 'Charlotte'}], 'per': [PER]}
    out['f65a_char_compagno'] = dict(ch, descrizione='Charlotte (95) in bottega alle 11: una balla di lana (190) nello '
                                     'zaino di Dupre, nessuna all\'Avatar', oggetti=[{'obj': 190, 'a': 'Dupre', 'dove': 'zaino'}])
    out['f65a_char_due'] = dict(ch, descrizione='Charlotte (95) in bottega alle 11: una balla di lana all\'Avatar e una '
                                'a Dupre, negli zaini', oggetti=[{'obj': 190, 'a': 'Avatar', 'dove': 'zaino'},
                                                                 {'obj': 190, 'a': 'Dupre', 'dove': 'zaino'}])
    out['f65a_char_borsa'] = dict(ch, descrizione='Charlotte (95) in bottega alle 11: una balla di lana nella borsa di '
                                  'Dupre', oggetti=[{'obj': 190, 'a': 'Dupre', 'dove': 'borsa'}])
    out['f65a_char_senza'] = dict(ch, descrizione='Charlotte (95) in bottega alle 11: nessuna lana nella compagnia')
    # Mortude (101) alle 10, in bottega (lavoro 144)
    out['f65a_mortude'] = {'descrizione': 'Mortude (101) in bottega alle 10, bit a zero', 'per': [PER], 'ora': '10:00',
                           'compagnia': {'pos': [378, 619, 0]}, 'png': [{'attore': 'Mortude'}]}
    # il facoltativo (4): le domande col nome, Anya (15) alla taverna e Nomaan (44) in bottega, alle 10, con 100 monete
    # all'Avatar (Anya: la posizione di f6/prove/banco/scenari/anya_runa_permesso.json, due caselle a est di lei)
    out['f65a_anya'] = {'descrizione': 'Anya (15) alla taverna alle 10, 100 monete all\'Avatar: le razioni', 'per': [PER],
                        'ora': '10:00', 'compagnia': {'pos': [381, 406, 0], 'formazione': [[0, 0], [1, 0], [1, 1], [0, 1]]},
                        'png': [{'attore': 'Anya'}], 'monete': [{'a': 'Avatar', 'quantita': 100, 'dove': 'zaino'}]}
    out['f65a_nomaan'] = {'descrizione': 'Nomaan (44) in bottega alle 10, 100 monete all\'Avatar: le munizioni', 'per': [PER],
                          'ora': '10:00', 'compagnia': {'pos': [130, 907, 0]}, 'png': [{'attore': 'Nomaan'}],
                          'monete': [{'a': 'Avatar', 'quantita': 100, 'dove': 'zaino'}]}
    return out


if __name__ == '__main__':
    d = os.path.join(QUI, 'scenari')
    os.makedirs(d, exist_ok=True)
    for nome, sc in tutti().items():
        json.dump(sc, open(os.path.join(d, nome + '.json'), 'w'), ensure_ascii=False, indent=1)
        print(nome)
