#!/usr/bin/env python3
"""F6.4, dialoghi seconda meta': scrive elenco.json per l'agente SITO (catalogo, indizi, «Fili ricuciti»).

Le righe dei listati si cercano nei file di mod/converse di oggi (testo, SETF, ADDKARMA...), quindi l'elenco resta giusto
se i listati si spostano: basta rilanciarlo. Le battute e le traduzioni vengono da testi_f64b.py.

    python3 elenco_f64b.py            scrive elenco.json accanto a questo file
    python3 elenco_f64b.py --stampa   lo stampa soltanto
"""
import json
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import testi_f64b  # noqa: E402

R = '/data/claude/ultima6'
MOD = os.path.join(R, 'mod', 'converse')
IT = {(l, t, en): it for l, t, en, it, _ in testi_f64b.TESTI}


def righe(listato):
    return open(os.path.join(MOD, listato + '.u6s'), encoding='latin-1').read().split('\n')


def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')


def riga(listato, cosa, dopo=0):
    """Il numero (da 1) della prima riga, dopo la riga DOPO, che contiene COSA (testo del listato, gia' con escape)."""
    for n, r in enumerate(righe(listato), 1):
        if n > dopo and cosa in r:
            return n
    raise SystemExit('%s: non trovo %r' % (listato, cosa))


def rif(listato, *nn):
    return 'mod/converse/%s.u6s:%s' % (listato, ', '.join(str(n) for n in nn))


def battuta(listato, en, tipo=''):
    n = riga(listato, 'TEXT "%s"' % esc(en)) if not tipo else riga(listato, 'KEYWORDS "%s"' % en)
    return {'riga': rif(listato, n), 'en': en, 'it': IT[(listato, tipo, en)]}


def setf(listato, bit, dopo=0):
    return riga(listato, 'SETF d3:235 EVAL d3:%d EVAL' % bit, dopo)


def elenco():
    M, P, K, S, D, O, L, B = ('A040_Manrel', 'A041_Penumbra', 'B035_Karina', 'B048_Sylaina', 'B058_de_Hugh',
                              'B060_Koranada', 'A059_Lenora', 'A060_Boskin')
    m_l002 = riga(M, 'L002:')
    s_l009 = riga(S, 'L009:')
    d_l002 = riga(D, 'L002:')
    fili = [
        {
            'id': 'fiori_per_beyvin', 'titolo': 'I fiori per Beyvin', 'decisioni': 'D20 a, D22 a, D23 a',
            'fonte_progetto': 'mappa/studio/PROGETTO_F6.md par. 3.4; mappa/studio/_lavoro/f6/fili.md par. 4.3',
            'listati': ['mod/converse/%s.u6s' % M],
            'png': [{'nome': 'Manrel', 'npc': 40, 'citta': 'Moonglow'}],
            'bit_accesi': [{'npc': 40, 'bit': 1, 'riga': rif(M, setf(M, 1)), 'stato_di': 'giocatore',
                            'significato': 'Manrel ha avuto la prova che i fiori sono arrivati alla tomba di Beyvin; '
                                           'il karma (+2) e\' dato'}],
            'bit_letti': [{'npc': 40, 'bit': 7, 'significato': 'fiori affidati (originale, src/converse/A040_Manrel.u6s:113)'}],
            'oggetti_letti': [{'obj': 139, 'nome': 'fiori', 'uso': 'nella compagnia (anche in una borsa nell'originale): nessuna domanda, nessuna penalita\''},
                              {'obj': 242, 'nome': "Runa dell'Onesta'", 'uso': 'nella compagnia: la prova della visita alla tomba'}],
            'karma': [{'quanto': 2, 'quando': 'una volta sola, al si\' con la runa', 'riga': rif(M, riga(M, 'ADDKARMA d3:2 EVAL'))}],
            'parole_nuove': [],
            'come_si_arriva': 'con il bit 7 (fiori affidati), la parola «fiori» (flow) o il ramo della cripta '
                              '(«beyvin», «cripta», «chiave», «porta», «serratura») portano a L002 (%s)' % rif(M, m_l002),
            'condizioni': [
                {'caso': 'bit 1 gia\' acceso', 'esito': 'solo il grazie', 'battuta': battuta(M, '"Thank you again for the flowers you left for Beyvin."')},
                {'caso': 'fiori (139) nella compagnia', 'esito': 'nessuna domanda, nessun karma',
                 'condizione_listato': 'IF d3:139 d3:0 OBJINPARTY d4:32769 NE EVAL',
                 'battuta': battuta(M, '"I see you still have flowers with you. Leave them at his tomb when you can; that\'s all I ask."')},
                {'caso': 'senza fiori: la domanda (dopo la riga originale «Spero che abbiate avuto modo di portare i fiori.»)',
                 'battuta': battuta(M, '\n\n"Did you leave them at his tomb?" ')},
                {'caso': 'no', 'esito': 'nessun karma', 'battuta': battuta(M, '"When you go, leave them for me. That\'s all I ask."')},
                {'caso': 'si\', con la Runa dell\'Onesta\' (242) nella compagnia', 'esito': 'SETF 1, +2 una volta sola',
                 'condizione_listato': 'IF d3:242 d3:0 OBJINPARTY d4:32769 NE EVAL',
                 'battute': [battuta(M, '"Then you\'ve seen him..."'), battuta(M, '\n\n"He\'d have liked daffodils better, but thank you."')]},
                {'caso': 'si\', senza la runa', 'esito': 'nessun karma, la domanda torna la volta dopo', 'battuta': battuta(M, '"I hope so."')},
            ],
            'per_il_sito': 'passo con il bit 1 di Manrel (40). Gli indizi NON nominano la runa ne\' la cripta prima del passo '
                           'runa_onesta/runa (PROGETTO_F6.md par. 3.4; critica_fedelta.md, «Nota per gli indizi di Manrel»): '
                           '«portategli una prova di essere stati nella tomba di Beyvin»; il resto solo con lo spoiler a «Tutto». '
                           'Il dialogo non nomina la runa.',
        },
        {
            'id': 'carta_di_nathaniel', 'titolo': 'La carta di Nathaniel', 'decisioni': 'D20 a, D23 a, D24 a',
            'fonte_progetto': 'PROGETTO_F6.md par. 3.4; f6/fili.md par. 4.4',
            'listati': ['mod/converse/%s.u6s' % S],
            'png': [{'nome': 'Sylaina', 'npc': 147, 'citta': 'vicino a Empath Abbey (84,179 dalle 11; con Sionnach, 179, '
                                                             'dalla mezzanotte alle 3 non parla)'}],
            'bit_accesi': [{'npc': 147, 'bit': 1, 'riga': rif(S, setf(S, 1)), 'stato_di': 'giocatore',
                            'significato': 'Sylaina sa dove portava la carta di Nathaniel; il karma (+5) e\' dato'}],
            'bit_letti': [{'npc': 116, 'bit': 4, 'significato': 'Homer ha avuto il mantello di tempesta (src/converse/B017_Homer.u6s:187)'},
                          {'npc': 179, 'uso': 'NPCNEARBY, originale: con Sionnach accanto lei congeda'}],
            'oggetti_letti': [{'obj': 389, 'nome': "tavola d'argento", 'uso': 'nella compagnia: tesoro trovato'}],
            'tesoro_trovato': {'condizione_listato': 'IF d4:389 d3:0 OBJINPARTY d4:32769 NE d3:116 d3:4 FLAG LOR EVAL',
                               'righe': rif(S, riga(S, 'IF d4:389'), riga(S, 'IF d4:389', riga(S, 'IF d4:389'))),
                               'come_nel_catalogo': 'i passi mappa_strappata/tesoro (389) e mappa_strappata/mantello (bit 4 di Homer)',
                               'nota': 'il mantello di tempesta (81) nella compagnia NON conta: nel mondo ce ne sono altri due '
                                       '(un cassettone a 233,131,0 a nord di Yew, W:dati/oggetti_0.json; un cadavere a 180,211,4, '
                                       'oggetti_4.json), e la battuta svelerebbe il tesoro a chi non l\'ha trovato'},
            'karma': [{'quanto': 5, 'quando': 'una volta sola, alla verita\'', 'riga': rif(S, riga(S, 'ADDKARMA d3:5 EVAL'))}],
            'oro': 'il dono lo paga l\'Avatar (attore 1: OBJCOUNT, DELETE, NEW a Sylaina), quanto si vuole, senza karma (D24 a); '
                   'col bit 1 lo si puo\' rifare a «tesoro»',
            'parole_nuove': [battuta(S, 'trea,teso', 'parole')],
            'come_si_arriva': '«pirata», «mappa», «carta» (dopo la sua risposta di sempre) o «tesoro», col tesoro trovato e il '
                              'bit 1 spento: la verita\' a L009 (%s), poi il dono a L010' % rif(S, s_l009),
            'battute': [battuta(S, '"Treasure? What treasure?"'),
                        battuta(S, '\n\nYou tell her where her husband\'s chart led: to Captain Hawkins\' buried treasure.'),
                        battuta(S, '\n\n"So the old scoundrel told me the truth, for once." She laughs, then her eyes mist over.'),
                        battuta(S, '\n\n"Sionnach says I should stop living on memories. Perhaps he\'s right."'),
                        battuta(S, '\n\nDo you give her a share of the gold? '),
                        battuta(S, '\nHow much do you give her? '),
                        battuta(S, 'You don\'t have that much.'),
                        battuta(S, '"Thank you, $G. I\'ll buy myself a new locket."'),
                        battuta(S, '"Fancy that: Nathaniel\'s old chart really did lead to a treasure. Thank you for telling me, $G."')],
            'per_il_sito': 'passo con il bit 1 di Sylaina (147); il tesoro come nel catalogo (389 o bit 4 di Homer). Con Sionnach '
                           'accanto Sylaina non parla: l\'indizio dica di cercarla di giorno (f6/fili.md:169). La parola «tesoro» '
                           'basta, anche «pirata» o «mappa».',
        },
        {
            'id': 'demone_del_deserto', 'titolo': 'Il demone del deserto', 'decisioni': 'D20 a, D21 a, D23 a',
            'fonte_progetto': 'PROGETTO_F6.md par. 3.4; f6/fili.md par. 4.5; revisione L6',
            'listati': ['mod/converse/%s.u6s' % D, 'mod/converse/%s.u6s' % O],
            'png': [{'nome': 'de Hugh', 'npc': 157, 'citta': "Serpent's Hold"}, {'nome': 'Koranada', 'npc': 159, 'citta': "Serpent's Hold"}],
            'bit_accesi': [{'npc': 157, 'bit': 1, 'riga': rif(D, setf(D, 1)), 'stato_di': 'mondo',
                            'significato': 'de Hugh ha rinunciato alla caccia (lo stato del mondo; nello stesso bit il karma dato)'}],
            'bit_letti': [{'npc': 141, 'bit': 0, 'significato': "Sin'Vraal conosciuto: gli si e' chiesto il nome (src/converse/B042_Sin_Vraal.u6s:10-13)",
                           'riga': rif(D, riga(D, 'IF d3:141 d3:0 FLAG EVAL'))},
                          {'npc': 157, 'bit': 1, 'chi_legge': 'Koranada', 'riga': rif(O, riga(O, 'IF d3:157 d3:1 FLAG EVAL'))}],
            'karma': [{'quanto': 2, 'quando': 'una volta sola, alla rinuncia', 'riga': rif(D, riga(D, 'ADDKARMA d3:2 EVAL'))}],
            'parole_nuove': [],
            'come_si_arriva': 'a de Hugh «demone», «uccidere», «sin\'vraal» (dopo la sua risposta di sempre), con il bit 0 di '
                              'Sin\'Vraal: L002 (%s); poi «esercito» e «demone» dicono la rinuncia. A Koranada «coraggio» o '
                              '«valore» col bit 1 di de Hugh' % rif(D, d_l002),
            'battute': [battuta(D, '\n\nYou tell him of Sin\'Vraal: a gargoyle who cannot fly, who fled a life of slavery among his own kind and lives alone in the desert.'),
                        battuta(D, '\n\n"A runaway slave, alone among the anthills..." He falls silent for a long while.'),
                        battuta(D, '\n\n"And I would have marched an army against him, to make my name. There is no glory in that. I shall find another deed worthy of note."'),
                        battuta(D, '"I have given up the hunt. My blade needs a worthier foe."'),
                        battuta(O, '"I hear from de Hugh that he has given up his hunt for the gargoyle of the desert. To stay one\'s hand can take more courage than to strike."'),
                        battuta(O, '\n\n"Perhaps he has begun to learn."')],
            'per_il_sito': 'passi col bit 0 di Sin\'Vraal (141) e col bit 1 di de Hugh (157). Chi parla con Sin\'Vraal senza '
                           'chiedergli il nome non accende il bit 0: l\'indizio lo dica (f6/fili.md:197). La narrazione racconta '
                           'che Sin\'Vraal non sa volare ed era schiavo: lo dice lui a «libero» e «gente» (src/converse/'
                           'B042_Sin_Vraal.u6s:19-35); la condizione resta il solo bit 0, come deciso.',
        },
        {
            'id': 'due_sorelle', 'titolo': 'Le due sorelle', 'decisioni': 'D20 a, D23 a',
            'fonte_progetto': 'PROGETTO_F6.md par. 3.4; f6/fili.md par. 4.6',
            'listati': ['mod/converse/%s.u6s' % P, 'mod/converse/%s.u6s' % K],
            'png': [{'nome': 'Penumbra', 'npc': 41, 'citta': 'Moonglow'},
                    {'nome': 'Karina', 'npc': 134, 'citta': 'zingara: Yew, Trinsic o Britain secondo il giorno (W:dati/personaggi.json, voce 134)'}],
            'bit_accesi': [{'npc': 41, 'bit': 4, 'riga': rif(P, setf(P, 4)), 'stato_di': 'giocatore',
                            'significato': 'Penumbra ha affidato all\'Avatar un saluto per Karina'},
                           {'npc': 134, 'bit': 1, 'riga': rif(K, setf(K, 1)), 'stato_di': 'giocatore',
                            'significato': 'Karina ha ricevuto il saluto; il karma (+2) e\' dato'}],
            'bit_letti': [{'npc': 41, 'bit': 0, 'significato': 'Penumbra incontrata (acceso al primo colloquio): la prova contro la bugia'},
                          {'npc': 41, 'bit': 4, 'chi_legge': 'Karina', 'riga': rif(K, riga(K, 'IF d3:41 d3:4 FLAG'))}],
            'karma': [{'quanto': 2, 'quando': 'una volta sola, al saluto riferito', 'riga': rif(K, riga(K, 'ADDKARMA d3:2 EVAL'))},
                      {'quanto': -2, 'quando': 'a ogni «si\'» senza aver mai incontrato Penumbra', 'riga': rif(K, riga(K, 'SUBKARMA d3:2 EVAL'))}],
            'parole_nuove': [battuta(P, 'kari,sist', 'parole')],
            'come_si_arriva': 'a Penumbra «karina» o «sorella»; a Karina «sorella» o «penumbra», poi «si\'» ad «Avete sue notizie?»',
            'battute': [battuta(P, '"Karina... I see her dancing in my visions. Tell her I am well, and that I think of her."'),
                        battuta(K, '\nYou give her Penumbra\'s message: she is well, and she thinks of her sister.'),
                        battuta(K, '\n\n"She thinks of me..." Her eyes fill with tears, and she throws her arms around you. "Thank you! Now I know she hasn\'t forgotten me."'),
                        battuta(K, '\nShe looks at you, hurt. "You haven\'t even met her, have you?"')],
            'casi_di_karina': ['bit 4 di Penumbra e bit 1 di Karina spento: il saluto, +2, SETF 1',
                               'bit 0 di Penumbra (anche col saluto gia\' riferito): la risposta di sempre, niente karma',
                               'senza il bit 0 di Penumbra: -2 a ogni bugia'],
            'per_il_sito': 'passi col bit 4 di Penumbra (41) e il bit 1 di Karina (134); l\'agenda di Karina col giorno (§3.8). '
                           'Il bit 4 di Penumbra non e\' un contatore: entra nell\'album (genera_album.py lo prende da se\').',
        },
    ]
    varianti = [
        {'listato': 'mod/converse/%s.u6s' % L, 'reazione': 'R13', 'parole': 'rele,deal,let,free,trad,swap,allo,go,out',
         'parole_it': 'libe,rila,patt,acco,scam,camb,usci,fuor,...', 'condizione': 'bit 2 di Lenora (59)',
         'riga': rif(L, riga(L, 'TEXT "%s"' % esc('"Free the thief? Never! The rune is found again, and he shall answer for his crime all the same."'))),
         'en': '"Free the thief? Never! The rune is found again, and he shall answer for his crime all the same."',
         'it': IT[(L, '', '"Free the thief? Never! The rune is found again, and he shall answer for his crime all the same."')],
         'nota': 'al posto di «Meglio che resti perduta» (decisione dell\'utente del 9/10/2026, PROGETTO_F6.md par. 7)'},
        {'listato': 'mod/converse/%s.u6s' % B, 'reazione': 'R14', 'parole': 'know,lie,lyin,fals,fool',
         'parole_it': 'bugi,ment,fals,frot,ball,...', 'condizione': 'bit 2 di Boskin (60)',
         'riga': rif(B, riga(B, 'TEXT "%s"' % esc('\n\n"Anyway, you\'ve got the rune now. Just don\'t go givin\' it back to them pompous blighters, eh?"'))),
         'en': '\n\n"Anyway, you\'ve got the rune now. Just don\'t go givin\' it back to them pompous blighters, eh?"',
         'it': IT[(B, '', '\n\n"Anyway, you\'ve got the rune now. Just don\'t go givin\' it back to them pompous blighters, eh?"')],
         'nota': 'dopo le due righe originali della confessione; niente patto (L002), quindi niente bit 1 ne\' il nascondiglio'},
        {'listato': 'mod/converse/%s.u6s' % B, 'reazione': 'R14', 'parole': 'rele,let,free,go,allo,set,home',
         'parole_it': 'libe,anda,casa,rila,...', 'condizione': 'bit 2 di Boskin (60)',
         'riga': rif(B, riga(B, 'TEXT "%s"' % esc('"Let me go? With the rune already in your \'ands, I ain\'t got nothin\' left to bargain with."'))),
         'en': '"Let me go? With the rune already in your \'ands, I ain\'t got nothin\' left to bargain with."\n\n"Put in a good word for me with \'Er Ladyship, will you, $G?"',
         'it': IT[(B, '', '"Let me go? With the rune already in your \'ands, I ain\'t got nothin\' left to bargain with."')] + ' ' +
               IT[(B, '', '\n\n"Put in a good word for me with \'Er Ladyship, will you, $G?"')].lstrip('\n'),
         'nota': 'niente domanda (L003): niente -5 di karma per una runa che l\'Avatar ha gia\', ne\' il nascondiglio ridetto'},
    ]
    return {
        'descrizione': 'F6.4, dialoghi seconda meta\' (agente dialoghi-b, 9/10/2026): quattro dei sei fili sciolti (i fiori di '
                       'Manrel, la carta di Nathaniel, il demone del deserto, le due sorelle) e le varianti di Lenora e Boskin '
                       'dopo R13 e R14. Generato da f6/prove/f64/dialoghi-b/elenco_f64b.py dai listati di mod/converse e da '
                       'testi_f64b.py (le traduzioni sono quelle di traduzione/dialoghi.po).',
        'regole': 'Karma nuovo una volta sola, dietro un bit che non si spegne; l\'unica penalita\' nuova e\' -2 a ogni bugia a '
                  'Karina (D23 a). Oggetti solo letti (OBJINPARTY), oro dall\'Avatar. Niente IF annidati. Parole chiave nuove: '
                  '«kari,sist» di Penumbra, «trea,teso» di Sylaina. Tutti i bit nuovi liberi prima (bit_prima.txt) e usati '
                  'solo da questi listati dopo (bit_dopo.txt). Le varianti di Lenora e Boskin non sono reazioni: niente bit, '
                  'karma o righe di diario.',
        'fili': fili,
        'dopo_la_reazione': varianti,
        'album': 'genera_album.py aggiunge Manrel 1, Penumbra 4, Karina 1, Sylaina 1, de Hugh 1 (da 300 coppie a 305 per '
                 'questo lavoro; 310 con l\'altro agente dei dialoghi)',
        'righe_spostate': 'il commento in testa sposta le righe di tutti gli otto listati; fra quelle citate dal sito: '
                          'R13 di Lenora (SETF 2 a %s) e R14 di Boskin (SETF 2 a %s): dati_f62.py --scrivi le rilegge '
                          '(alle 10:37 reazioni.json e catalogo.json le avevano gia\')' % (rif(L, setf(L, 2)), rif(B, setf(B, 2))),
    }


def main():
    e = elenco()
    s = json.dumps(e, ensure_ascii=False, indent=1)
    if '--stampa' in sys.argv:
        print(s)
        return
    open(os.path.join(QUI, 'elenco.json'), 'w', encoding='utf-8').write(s + '\n')
    print('scritto', os.path.join(QUI, 'elenco.json'))


if __name__ == '__main__':
    main()
