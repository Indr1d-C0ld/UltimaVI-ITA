#!/usr/bin/env python3
"""F6.5, la resurrezione pagata (dialoghi-b): scrive gli scenari del banco per le prove nel gioco, in scenari/.

Tutti alle 10:00 nella sala del trono, senza i gargoyle dell'inizio, Shamino caduto (come lo scrive l'originale: il
corpo 339 con la qualita' 3 e dentro il suo inventario, con le sue 65 monete), il guaritore accanto all'Avatar,
a est. Alle 10 per i sei guaritori vale la PRIMA voce dell'agenda (W:dati/personaggi.json), quindi anche in
ScummVM restano dove li mette il salvataggio, col lavoro scritto (banco/LEGGIMI.md, «ScummVM e le agende»).
Tiberius e Stephanie vogliono il lavoro 144 (32 VAR d3:144, mod/converse/A026_Tiberius.u6s, B049_Stephanie.u6s);
gli altri non lo guardano e hanno quello dell'agenda.

Il pacchetto: Avatar 0 monete, Dupre 30 nella borsa, Iolo 15, Shamino 65 (finiscono nel corpo).

    python3 scenari_f65b.py        scrive scenari/r*.json
"""
import json
import os

QUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(QUI, 'scenari')

GUARITORI = {'Tiberius': (400, 144), 'Dargoth': (400, None), 'Tara': (400, None), 'Tobatha': (400, None),
             'Dezana': (400, None), 'Stephanie': (350, 144)}


def base(guaritore, descr, per, note):
    prezzo, lavoro = GUARITORI[guaritore]
    png = {'attore': guaritore, 'vicino': [1, 0]}
    if lavoro:
        png['lavoro'] = lavoro
    return {
        'descrizione': descr,
        'per': per,
        'note': note,
        'ora': '10:00',
        'togli': [{'obj': 335, 'pos': [307, 350, 0]}],
        'png': [png],
        'prova': {'schermate': [{'nome': 'zaino_dupre', 'tasti': ['F2', 'sleep:1.5']}]},
    }


def scenari():
    out = {}
    # r1: il corpo nella borsa di Dupre (con le 65 monete di Shamino), il prezzo esatto sciolto nello zaino di Dupre
    for g, (prezzo, _) in GUARITORI.items():
        sc = base(g, 'F6.5 R1 (%s): Shamino caduto, il corpo (con le sue 65 monete) nella borsa di Dupre; Dupre con %d monete '
                     'esatte sciolte nello zaino, dopo la borsa; %s accanto' % (g, prezzo, g),
                  ['F6.5, D32 a e D53 a: chi porta il corpo e ha le monete paga il prezzo prima di RESURRECT'],
                  'Le 30 monete della borsa di Dupre sono tolte (monete esatte). Il corpo sta nella borsa, che viene prima '
                  'delle monete sciolte: DELETE prende prima le 65 del corpo (paga il morto, D53 a, prove d1 e sd1), poi '
                  'il resto dallo zaino. Atteso dopo: Dupre 65 sciolte, Shamino vivo senza monete, %d monete in meno nella '
                  'compagnia.' % prezzo)
        sc['morto'] = {'attore': 'Shamino', 'portatore': 'Dupre', 'dove': 'borsa'}
        sc['monete'] = [{'a': 'Dupre', 'quantita': prezzo, 'dove': 'zaino'}]
        sc['prova']['schermate'].append({'nome': 'borsa_dupre', 'tasti': ['F2', 'sleep:1.5', 'Tab', 'sleep:0.6', 'Return', 'sleep:1.5']})
        out['r1_%s' % g.lower()] = sc
    # Tiberius: le altre configurazioni
    sc = base('Tiberius', 'F6.5 R2 (Tiberius): il corpo nello ZAINO di Dupre, in fondo all\'inventario; le 400 monete '
                          'nella borsa di Dupre, che viene prima del corpo',
              ['F6.5: il corpo nello zaino, e il vivo che paga per primo perche\' la sua borsa viene prima del corpo'],
              'Monete esatte: tolte le 30, 400 nella borsa. Atteso: la pila della borsa sparisce, il corpo non e\' toccato, '
              'Shamino torna con le sue 65.')
    sc['morto'] = {'attore': 'Shamino', 'portatore': 'Dupre', 'dove': 'zaino'}
    sc['monete'] = [{'a': 'Dupre', 'quantita': 400, 'dove': 'borsa'}]
    out['r2_tiberius_zaino'] = sc
    sc = base('Tiberius', 'F6.5 R3 (Tiberius): l\'oro dentro il corpo. Il corpo nello zaino di Dupre con le 65 monete di '
                          'Shamino e 335 aggiunte (400); Dupre con le sue 30 nella borsa',
              ['F6.5: la prova B5 di P-B5 con la correzione: OBJCOUNT conta anche l\'oro del corpo (430), DELETE toglie 400'],
              'Monete esatte di Dupre: 30 nella borsa; poi 335 monete in piu\' dentro il corpo (contenitore 339, esatte '
              'false). La borsa viene prima del corpo: atteso che DELETE prenda le 30 della borsa e 370 dal corpo, e che '
              'Shamino torni con 30.')
    sc['morto'] = {'attore': 'Shamino', 'portatore': 'Dupre', 'dove': 'zaino'}
    sc['monete'] = [{'a': 'Dupre', 'quantita': 30, 'dove': 'borsa'},
                    {'a': 'Dupre', 'quantita': 335, 'dove': 'borsa', 'contenitore': 339, 'esatte': False}]
    out['r3_tiberius_nel_corpo'] = sc
    sc = base('Tiberius', 'F6.5 R4 (Tiberius): meno di 400 al portatore. Il corpo (65 monete) nella borsa di Dupre, Dupre '
                          '30 nella borsa, Avatar 100, Iolo 300',
              ['F6.5: la colletta dell\'originale resta com\'e\' (prova B2/d3)'],
              'OBJCOUNT di Dupre 95 (30 e le 65 del corpo): la colletta. Avatar 100, Dupre 95, Iolo il resto (205): '
              'atteso Avatar 0, Dupre 0, Iolo 95, Shamino senza monete.')
    sc['morto'] = {'attore': 'Shamino', 'portatore': 'Dupre', 'dove': 'borsa'}
    sc['monete'] = [{'a': 'Dupre', 'quantita': 30, 'dove': 'borsa'}, {'a': 'Avatar', 'quantita': 100, 'dove': 'zaino'},
                    {'a': 'Iolo', 'quantita': 300, 'dove': 'zaino'}]
    out['r4_tiberius_colletta'] = sc
    sc = base('Tiberius', 'F6.5 R5 (Tiberius): la compagnia povera. Il corpo (65 monete) nella borsa di Dupre, Dupre 30 '
                          'nella borsa, Iolo 15, Avatar 0',
              ['F6.5: con meno di 400 in tutto «Siete a corto di ... monete», niente cambia (prova B3)'],
              'In tutto 110 monete contando le 65 del corpo: atteso «a corto di 290 monete», niente tolto, Shamino '
              'ancora caduto.')
    sc['morto'] = {'attore': 'Shamino', 'portatore': 'Dupre', 'dove': 'borsa'}
    out['r5_tiberius_povera'] = sc
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    for nome, sc in scenari().items():
        p = os.path.join(OUT, nome + '.json')
        with open(p, 'w', encoding='utf-8') as f:
            json.dump(sc, f, ensure_ascii=False, indent=1)
            f.write('\n')
        print(p)


if __name__ == '__main__':
    main()
