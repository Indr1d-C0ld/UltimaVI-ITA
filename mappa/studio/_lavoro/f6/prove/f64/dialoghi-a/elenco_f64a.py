#!/usr/bin/env python3
"""F6.4, dialoghi prima meta': scrive elenco.json per l'agente SITO (missioni, indizi, traguardi, cronista).

Per ogni filo (la colomba di Cove, "Troppo tardi?", l'obolo a Heftimus): listati, bit (chi li accende, dove, di chi
e' lo stato per la F7), karma, parole chiave (EN e IT, nuove o no), condizioni, battute EN/IT con il percorso:riga
del listato e del .po, fonti; in piu' le varianti dopo la chiusura e i passi proposti per il catalogo. Le righe si
cercano nei listati veri di mod/converse e in traduzione/dialoghi.po, quindi l'elenco va rifatto se si spostano.

    python3 elenco_f64a.py            scrive elenco.json accanto
    python3 elenco_f64a.py --controlla  dice solo se elenco.json e' gia' cosi'
"""
import json
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
R = '/data/claude/ultima6'
sys.path.insert(0, QUI)
import po_f64a  # noqa: E402  (le traduzioni: T)

MOD = os.path.join(R, 'mod', 'converse')
PO = os.path.join(R, 'traduzione', 'dialoghi.po')


def righe(sid):
    return open(os.path.join(MOD, sid + '.u6s'), encoding='latin-1').read().split('\n')


def riga_di(sid, pattern, dopo=0):
    """Il numero (da 1) della prima riga del listato che contiene pattern (testo semplice), dalla riga dopo+1."""
    for i, r in enumerate(righe(sid), 1):
        if i > dopo and pattern in r:
            return i
    raise SystemExit('non trovo %r in %s' % (pattern, sid))


def lit(msgid):
    """La forma di una battuta come sta in TEXT "..." nel listato."""
    return msgid.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')


def riga_po(ctxt, msgid):
    """La riga del msgid nel .po (quella di 'msgid'), cercata dopo il msgctxt giusto."""
    testo = open(PO, encoding='utf-8').read().split('\n')
    q = '"' + lit(msgid) + '"'
    for i, r in enumerate(testo):
        if r == 'msgctxt "%s"' % ctxt and i + 1 < len(testo) and testo[i + 1] == 'msgid ' + q:
            return i + 2
    return None


def battuta(sid, msgid, quando, kw=False):
    ctxt = sid + ('|parole' if kw else '')
    k = (ctxt, msgid)
    if kw:
        n = riga_di(sid, 'KEYWORDS "%s"' % msgid)
    else:
        n = riga_di(sid, 'TEXT "%s"' % lit(msgid))
    d = {'listato': 'mod/converse/%s.u6s:%d' % (sid, n), 'quando': quando, 'en': msgid,
         'it': po_f64a.T.get(k), 'po': 'traduzione/dialoghi.po:%s' % riga_po(ctxt, msgid)}
    if d['it'] is None:
        raise SystemExit('manca la traduzione di %r' % (k,))
    return d


def esistente(sid, msgid, quando):
    """Una battuta dell'originale riusata (la traduzione e' quella di sempre, letta dal .po)."""
    import u6po
    po = u6po.read(PO)
    e = po[(sid, msgid)]
    n = riga_di(sid, 'TEXT "%s"' % lit(msgid))
    return {'listato': 'mod/converse/%s.u6s:%d' % (sid, n), 'quando': quando, 'en': msgid, 'it': e.msgstr,
            'po': 'traduzione/dialoghi.po:%s' % riga_po(sid, msgid), 'originale': True}


def main():
    sys.path.insert(0, os.path.join(R, 'tools'))
    A, L, S = 'B024_Artegal', 'A019_Lazeena', 'B027_Sasha'
    F, G, W, C, H = 'B073_Goodscrafter', 'B074_Healer', 'B075_Weaponsmith', 'B076_Foodmaker', 'A047_Heftimus'
    statue = 'IF d3:189 0 FLAG d3:190 0 FLAG LAND d3:191 0 FLAG LAND EVAL'

    colomba = {
        'id': 'colomba_cove',
        'titolo': 'La colomba di Cove',
        'progetto': 'mappa/studio/PROGETTO_F6.md par. 3.4 (riga della tabella e precisazione "Artegal parla, nell'originale"); '
                    'D20 (a), D23 (a); scheda in mappa/studio/_lavoro/f6/fili.md par. 4.1; correzione M2 della '
                    'revisione (par. 8.1; f6/critica_fedelta.md "M2" e par. 5)',
        'in_breve': "Lazeena, la cantastorie di Britain, canta del suo Artagel partito per il Santuario della "
                    "Compassione e mai tornato; lui e' Artegal, ferito e senza nome in un letto di Cove. Sentito il "
                    "nome di Lazeena, Artegal ha un attimo di lucidita' e manda a dire che e' vivo; l'Avatar lo "
                    "racconta a Lazeena, che canta una strofa di sollievo. Sasha, l'infermiera, indica il letto.",
        'listati': ['mod/converse/%s.u6s' % s for s in (A, L, S)],
        'png': {'19': 'Lazeena (Britain, Taverna del Cinghiale Blu dalle 10 alle 22)',
                '123': 'Artegal (Cove, letto a 570,364; tipo "persona che dorme" finche\' non si sa il nome)',
                '126': 'Sasha (Cove, infermeria, dalle 7 alle 20)'},
        'bit': [
            {'npc': 123, 'png': 'Artegal', 'bit': 0, 'significato': "conosciuto: da qui il nome compare "
             "sullo schermo (\"Parla-Artegal\" invece di \"persona che dorme\")", 'stato_di': 'giocatore',
             'acceso': 'mod/converse/%s.u6s:%d' % (A, riga_di(A, 'SETF d3:235 EVAL 0 EVAL'))},
            {'npc': 123, 'png': 'Artegal', 'bit': 1, 'significato': "ha mandato il messaggio a Lazeena (attimo "
             "di lucidita')", 'stato_di': 'mondo', 'acceso': 'mod/converse/%s.u6s:%d' % (A, riga_di(A, 'SETF d3:235 EVAL d3:1 EVAL'))},
            {'npc': 19, 'png': 'Lazeena', 'bit': 1, 'significato': "ha saputo che Artegal e' vivo e ha cantato "
             "la strofa di sollievo; il karma e' dato", 'stato_di': "mondo (Lazeena sa che Artegal vive) e "
             "giocatore (karma)", 'acceso': 'mod/converse/%s.u6s:%d' % (L, riga_di(L, 'SETF d3:235 EVAL d3:1 EVAL'))},
        ],
        'bit_letti': [{'npc': 123, 'bit': 1, 'da': 'mod/converse/%s.u6s:%d' % (L, riga_di(L, 'IF d3:123 d3:1 FLAG EVAL'))}],
        'karma': [{'quanto': 5, 'una_volta': 'dietro il bit 1 di Lazeena', 'dove': 'mod/converse/%s.u6s:%d'
                   % (L, riga_di(L, 'ADDKARMA d3:5 EVAL')), 'quando': "la strofa di sollievo (Lazeena, a "
                   "\"arte\"/\"arta\", con il bit 1 di Artegal)"}],
        'chiavi': [
            {'listato': A, 'en': 'laze,dove', 'it': po_f64a.T[(A + '|parole', 'laze,dove')], 'nuove': True,
             'nota': "il nome di lei e la sua Colomba; nessuna chiave di Artegal prima (solo bye e *)"},
            {'listato': L, 'en': 'arta', 'it': 'arte,arta', 'nuove': False,
             'nota': "la chiave originale di Lazeena; nella canzone inglese @Artagel, in quella italiana @Artegal"},
            {'listato': S, 'en': 'arta,arte,laze', 'it': po_f64a.T[(S + '|parole', 'arta,arte,laze')], 'nuove': True,
             'nota': 'facoltativa'},
        ],
        'condizioni': [
            "Artegal, a laze/colo/dove: la prima volta (proprio bit 1 spento) la lucidita' e i bit 0 e 1; poi un mormorio. "
            "Non guarisce: per Sasha servira' il tempo.",
            "Lazeena, a arte/arta: con il proprio bit 1 la riga dopo; altrimenti, con il bit 1 di Artegal, il "
            "racconto, la strofa, +5 e il bit 1; altrimenti la risposta originale (\"Egli e' un guaritore, sapete\").",
            "Sasha, a arte/arta/laze: sempre la stessa riga, non legge ne' accende bit.",
        ],
        'condizioni_listato': [
            '%s: IF d3:235 d3:1 FLAG EVAL -> riga dopo, poi IF d3:123 d3:1 FLAG EVAL -> L100 (la strofa)' % L,
            '%s: IF d3:235 d3:1 FLAG EVAL -> mormorio; altrimenti SETF 0, SETF 1' % A,
        ],
        'battute': [
            battuta(A, 'laze,dove', 'parole chiave nuove di Artegal', kw=True),
            battuta(A, 'His eyes clear for a moment.', 'Artegal, la prima volta'),
            battuta(A, '\n\n"Lazeena... my Dove... She waits for me in Britain."', 'Artegal, la prima volta'),
            battuta(A, '\n\n"Tell her Artegal lives. Tell her I will come home..."', 'Artegal, la prima volta'),
            battuta(A, '\n\nThen the pain takes him again.', 'Artegal, la prima volta'),
            battuta(A, '"Tell my Dove..." he murmurs.', 'Artegal, le volte dopo'),
            battuta(L, 'You tell her of the scarred man in Cove who spoke her name.', 'Lazeena, la strofa'),
            battuta(L, '\n\nShe sings.\n\n"He lives! In Cove he lies, by his wounds laid low, ', 'Lazeena, la strofa'),
            battuta(L, 'yet home to his Dove he\'ll come, this I know."', 'Lazeena, la strofa'),
            battuta(L, '\n\n"Thou hast given me back my song."', 'Lazeena, la strofa (poi +5)'),
            battuta(L, 'She smiles. "When his wounds have healed he\'ll come home to me, ', 'Lazeena, le volte dopo'),
            battuta(L, 'and together again we shall sing, thou\'lt see."', 'Lazeena, le volte dopo'),
            esistente(L, '"He is a healer, you see."', 'Lazeena, prima del messaggio (originale)'),
            battuta(S, 'arta,arte,laze', 'parole chiave nuove di Sasha', kw=True),
            battuta(S, 'Sasha nods toward the scarred man.', 'Sasha'),
            battuta(S, '\n\n"In his pain he calls a woman\'s name... Lazeena, I think."', 'Sasha'),
        ],
        'passi_proposti': [
            {'id': 'lazeena', 'condizione': {'tipo': 'flag', 'npc': 19, 'bit': 0},
             'nota': "conoscere Lazeena (chiederle il nome); oppure nessun passo d'apertura: la canzone (rima) "
                     "non accende bit"},
            {'id': 'artegal', 'condizione': {'tipo': 'flag', 'npc': 123, 'bit': 1},
             'nota': "Artegal manda il messaggio (accende anche il bit 0)"},
            {'id': 'sollievo', 'condizione': {'tipo': 'flag', 'npc': 19, 'bit': 1},
             'nota': 'la strofa di Lazeena, +5 di karma (chiude il filo)'},
        ],
        'note_indizi': [
            "Senza spoiler: Lazeena, a Britain, canta di un Artagel partito per il Santuario della Compassione; dei "
            "superstiti di quella spedizione giacciono feriti a Cove (lo dicono Geoffrey e Sasha nell'originale).",
            "A meta': a Cove i feriti non hanno nome; l'infermiera Sasha sa chi chiama Lazeena; il ferito risponde al "
            "nome di Lazeena (o della sua Colomba).",
            "Tutto: tornare da Lazeena e chiederle di Artegal (arte/arta).",
            "Il bit 0 di Lazeena c'e' gia' nel traguardo 'Volti di Britain' del catalogo (bit_f64a.py, bit_prima.txt).",
        ],
        'fonti': [
            'src/converse/A019_Lazeena.u6s:33-47 (la canzone, "arta")', 'src/converse/B024_Artegal.u6s:1-18',
            'src/converse/B023_Gilron.u6s:3 (il febbricitante e\' Gilron)', 'src/converse/B027_Sasha.u6s:22, 54, 58',
            'src/converse/A007_Geoffrey.u6s:19-27 (la spedizione)', 'traduzione/bug_originali.md:73 (Artagel/Artegal)',
            'mappa/studio/_lavoro/f6/fili.md:62-69 (prova P-F1), 75-95', 'mappa/studio/PROGETTO_F6.md:494, 503',
            'mappa/web/dati/personaggi.json, voci 19, 123, 126',
        ],
        'misure': {'B024_Artegal': [245, 524], 'A019_Lazeena': [2052, 2394], 'B027_Sasha': [3547, 3686]},
    }

    fabbricante = {
        'id': 'troppo_tardi',
        'titolo': 'Troppo tardi?',
        'progetto': 'mappa/studio/PROGETTO_F6.md par. 3.4; D20 (a), D23 (a); scheda in '
                    'mappa/studio/_lavoro/f6/fili.md par. 4.2',
        'in_breve': "Il Fabbricante gargoyle (in italiano l'Artigiano) ha perso la famiglia nei cataclismi e non "
                    "crede che l'Avatar farebbe nulla per aiutare; il Guaritore, il Cuoco e l'Armaiolo dicono che "
                    "soffre, e l'Armaiolo che gli serve un viaggio alle catacombe dei tre principi. Dopo le tre statue "
                    "(Mondain, Minax, Exodus) l'Avatar gli racconta che cosa hanno insegnato, e lui torna al lavoro. "
                    "Gli altri tre lo notano, una riga ciascuno.",
        'listati': ['mod/converse/%s.u6s' % s for s in (F, G, W, C)],
        'png': {'172': "Fabbricante / Artigiano (Goodscrafter; bottega a 112,132,5 dalle 10 alle 18)",
                '173': 'Guaritore (Healer)', '174': 'Armaiolo (Weaponsmith)', '175': 'Cuoco (Foodmaker)',
                '189-191': 'le statue di Mondain, Minax ed Exodus nelle catacombe (solo lette)'},
        'requisiti': "per parlare con i gargoyle servono la lingua gargoyle e l'Amuleto della Sottomissione nella "
                     "compagnia (come nell'originale: src/converse/B073_Goodscrafter.u6s:7-19)",
        'bit': [
            {'npc': 172, 'png': 'Fabbricante (Artigiano)', 'bit': 1, 'significato': "torna al lavoro; il karma e' "
             "dato", 'stato_di': 'mondo', 'acceso': 'mod/converse/%s.u6s:%d' % (F, riga_di(F, 'SETF d3:235 EVAL d3:1 EVAL'))},
        ],
        'bit_letti': [
            {'npc': n, 'bit': 0, 'da': 'mod/converse/%s.u6s:%d' % (F, riga_di(F, statue)),
             'nota': 'si accende al congedo della statua (src/converse/%s)' % w}
            for n, w in ((189, 'B090_Mondain.u6s:114'), (190, 'B091_Minax.u6s:113'), (191, 'B092_Exodus.u6s:111'))
        ] + [{'npc': 172, 'bit': 1, 'da': 'mod/converse/%s.u6s:%d' % (s, riga_di(s, 'IF d3:172 d3:1 FLAG EVAL'))}
             for s in (G, W, C)],
        'karma': [{'quanto': 5, 'una_volta': 'dietro il bit 1 del Fabbricante', 'dove': 'mod/converse/%s.u6s:%d'
                   % (F, riga_di(F, 'ADDKARMA d3:5 EVAL')), 'quando': "il racconto delle tre statue (parole nuove "
                   "cont/pass/dili/prin, o soff/aiut/non), con i bit 0 di 189, 190 e 191"}],
        'chiavi': [
            {'listato': F, 'en': 'cont,pass,dili,prin', 'it': po_f64a.T[(F + '|parole', 'cont,pass,dili,prin')],
             'nuove': True, 'nota': "controllo, passione, diligenza, principi (uguali in italiano e in inglese); "
             "senza le tre statue rispondono come \"*\" (stesse voci del .po)"},
            {'listato': F, 'en': 'suff,no,help', 'it': 'soff,aiut,non,suff,help', 'nuove': False,
             'nota': "la chiave originale; con le statue fa la chiusura"},
            {'listato': '%s, %s, %s' % (G, W, C), 'en': 'good', 'it': 'arti,good', 'nuove': False,
             'nota': "le chiavi originali del contorno"},
        ],
        'condizioni': [
            "Fabbricante, a cont/pass/dili/prin o soff/aiut/non: con il proprio bit 1 la riga dopo; altrimenti, con "
            "i bit 0 delle tre statue, il racconto, +5 e il bit 1; altrimenti la risposta di \"*\" (le parole nuove) "
            "o quella originale (soff/aiut/non). Con due statue su tre niente (provato nell'originale).",
            "Con il bit 1 il Fabbricante saluta \"Essere tornato a fabbricare, come vedete, nobile creatura.\" e "
            "le risposte che smentirebbero la chiusura hanno una variante (sotto, varianti).",
            "Guaritore, Armaiolo, Cuoco: alla parola \"arti\"/\"good\", con il bit 1 del Fabbricante, una riga "
            "nuova; leggono soltanto.",
        ],
        'condizioni_listato': ['%s: %s -> L101 (la chiusura); IF d3:235 d3:1 FLAG EVAL -> L102 (dopo)' % (F, statue),
                               '%s, %s, %s: IF d3:172 d3:1 FLAG EVAL' % (G, W, C)],
        'battute': [
            battuta(F, 'cont,pass,dili,prin', 'parole chiave nuove del Fabbricante', kw=True),
            battuta(F, 'You tell him what the three statues taught you: that control begins with oneself, that '
                       'passion must be directed, that diligence needs a goal.', 'la chiusura'),
            battuta(F, '\n\nThe gargoyle is silent for a long while.', 'la chiusura'),
            battuta(F, '\n\n"To have heard such words from the weaponsmith, and to have scorned them."', 'la chiusura'),
            battuta(F, '\n\n"To hear them now from the one I blamed..."', 'la chiusura'),
            battuta(F, '\n\nHe looks at his idle claws. "To feel them remember their craft."', 'la chiusura (poi +5)'),
            battuta(F, '"To have my craft again, noble one. To keep your words close."',
                    'dopo, alle stesse parole (cont/pass/dili/prin, soff/aiut/non)'),
            battuta(F, '"To be crafting again, as you see, noble one."', 'il saluto dopo la chiusura'),
            battuta(G, '"The goodscrafter? To see him at work again, and to be glad of it."',
                    'il Guaritore, "arti"/"good", dopo'),
            battuta(W, '"The goodscrafter? To admit that he honors my late master\'s memory now."',
                    "l'Armaiolo, \"arti\"/\"good\", dopo"),
            battuta(C, '"The goodscrafter? To have cooked his first meal in a month!" the huge gargoyle laughs.',
                    'il Cuoco, "arti"/"good", dopo'),
        ],
        'varianti': [
            battuta(F, '"To have thought it too late for me. To have been wrong."', 'Fabbricante, "tard,trop" dopo'),
            battuta(F, '"To grieve still for my family. But to blame you no longer."', 'Fabbricante, "dolo,lutt,pena" dopo'),
            battuta(F, '\n\n"And to have a reason to make @goods again."', 'Fabbricante, "lavo,mest" dopo (dopo "Essere un artigiano.")'),
            battuta(F, '"To wish you a safe journey, noble one."\n', 'Fabbricante, il congedo dopo'),
            {'listato': 'mod/converse/%s.u6s:%d' % (F, riga_di(F, '"\\"To not have a name.\\""')), 'quando':
             'Fabbricante, "nome" dopo: salta "Non avere piu\' niente, ormai..."', 'senza_voci_nuove': True},
            {'listato': 'mod/converse/%s.u6s:%d' % (F, riga_di(F, 'KEYWORDS "*"')), 'quando':
             'Fabbricante, "*" dopo: salta "Non importarmi piu\' di niente, ormai."', 'senza_voci_nuove': True},
            battuta(W, '"To have called him a dishonor. To call him so no longer."', 'Armaiolo, "diso,dish" dopo'),
            {'listato': 'mod/converse/%s.u6s:%d' % (W, riga_di(W, 'KEYWORDS "appr"')), 'quando':
             "Armaiolo, \"appr\" dopo: salta \"come quell'inetto dell'artigiano\"", 'senza_voci_nuove': True},
            {'listato': 'mod/converse/%s.u6s:%d' % (G, riga_di(G, 'KEYWORDS "fami"')), 'quando':
             'Guaritore, "fami" dopo: salta "sempre meno pazienza per la sua apatica autocommiserazione"',
             'senza_voci_nuove': True},
        ],
        'nota_varianti': "Le varianti dopo la chiusura non erano nell'elenco deciso (come le 8 della F6.2 e le 15 "
                         "della F6.3, approvate dall'utente): senza, il Fabbricante e gli altri si contraddirebbero "
                         "da una battuta all'altra. Da far approvare.",
        'passi_proposti': [
            {'id': 'fabbricante', 'condizione': {'tipo': 'flag', 'npc': 172, 'bit': 0}, 'nota': 'conoscere il '
             'Fabbricante (il bit 0 si accende al primo saluto, con lingua e amuleto)'},
            {'id': 'statue', 'condizione': {'tipo': 'tutte', 'di': [{'tipo': 'flag', 'npc': n, 'bit': 0}
                                                                     for n in (189, 190, 191)]},
             'nota': "le tre statue (le stesse condizioni di 'Vecchi nemici' e dei passi della sacra missione)"},
            {'id': 'al_lavoro', 'condizione': {'tipo': 'flag', 'npc': 172, 'bit': 1}, 'nota': 'torna al lavoro, '
             '+5 di karma (chiude il filo)'},
        ],
        'note_indizi': [
            "Senza spoiler: il Fabbricante non crede che possiate aiutarlo; il Guaritore, il Cuoco e l'Armaiolo "
            "parlano di lui (chiave 'arti'), l'Armaiolo dice che gli servirebbe un viaggio alle catacombe.",
            "A meta': ciò che insegnano i santuari delle catacombe e' cio' che gli manca; tornate da lui quando li "
            "avrete ascoltati tutti e tre.",
            "Tutto: parlategli dei tre principi (controllo, passione, diligenza) o di aiuto.",
            "Le statue sono un passo della missione principale (sacra_missione/controllo, passione, diligenza): "
            "l'indizio non deve nominarle prima che il giocatore le abbia trovate.",
        ],
        'fonti': [
            'src/converse/B073_Goodscrafter.u6s:7-19, 21-30, 45-47, 65-71, 73-75',
            'src/converse/B074_Healer.u6s:74-92', 'src/converse/B076_Foodmaker.u6s:58-65',
            'src/converse/B075_Weaponsmith.u6s:69-99, 157-164',
            'src/converse/B090_Mondain.u6s:45-47, 98-114', 'src/converse/B091_Minax.u6s:44-46, 113',
            'src/converse/B092_Exodus.u6s:42, 111', 'mappa/studio/_lavoro/f6/fili.md:97-122',
            'mappa/studio/PROGETTO_F6.md:495', 'mappa/web/dati/catalogo.json, traguardo vecchi_nemici',
            'traduzione/glossario.md (Controllo, Passione, Diligenza; Falso Profeta)',
        ],
        'misure': {'B073_Goodscrafter': [1329, 2354], 'B074_Healer': [2899, 2985],
                   'B075_Weaponsmith': [4985, 5152], 'B076_Foodmaker': [2744, 2854]},
    }

    obolo = {
        'id': 'obolo',
        'titolo': "L'obolo (il gesto della virtu')",
        'progetto': 'mappa/studio/PROGETTO_F6.md par. 3.5; D28 (a); scheda in mappa/studio/_lavoro/f6/motore.md '
                    'par. 3.2, forma A; correzione M3 della revisione (par. 8.1: niente notizia della mappa in regalo)',
        'in_breve': "La prima volta che si danno a Heftimus almeno 10 monete, dopo il suo grazie, una battuta nuova "
                    "e +2 di karma; poi l'obolo resta un gesto senza karma, come nell'originale. Niente in cambio: "
                    "la notizia del pezzo di mappa costa sempre 20 monete, o 10 contrattando.",
        'listati': ['mod/converse/%s.u6s' % H],
        'png': {'47': 'Heftimus (Jhelom; dalle 7 alle 18 vicino a 153,857)'},
        'bit': [{'npc': 47, 'png': 'Heftimus', 'bit': 1, 'significato': "prima elemosina di almeno 10 monete; il "
                 "karma e' dato", 'stato_di': 'giocatore', 'acceso': 'mod/converse/%s.u6s:%d'
                 % (H, riga_di(H, 'SETF d3:235 EVAL d3:1 EVAL'))}],
        'karma': [{'quanto': 2, 'una_volta': 'dietro il bit 1 di Heftimus', 'dove': 'mod/converse/%s.u6s:%d'
                   % (H, riga_di(H, 'ADDKARMA d3:2 EVAL')), 'quando': "subito dopo il grazie, se la somma data "
                   "(variabile 0, INPUT) e' almeno 10"}],
        'oro': "lo paga l'Avatar: DELETE dall'attore 1, NEW a Heftimus, come nell'originale (righe 25-26 di src)",
        'chiavi': [{'listato': H, 'nuove': False, 'nota': 'nessuna parola chiave nuova: la domanda e\' quella '
                    'originale ("Gli date del denaro?", "Quanto gli date?")'}],
        'condizioni': ["Heftimus: IF somma >= 10 e bit 1 spento -> la battuta, +2, bit 1. Con meno di 10, o le volte "
                       "dopo, solo il grazie dell'originale."],
        'condizioni_listato': ['%s: IF 0 VAR d3:10 GE d3:235 d3:1 FLAG d3:0 EQ LAND EVAL' % H],
        'battute': [
            battuta(H, '\n\nHe bites one of the coins, then looks at you a long while.', 'la prima elemosina di almeno 10'),
            battuta(H, '\n\n"Most folk toss old Heftimus a coin an\' hurry on. Ye\'ve a big heart, matey."',
                    'la prima elemosina di almeno 10 (poi +2)'),
        ],
        'traguardo_proposto': {'titolo': 'Un cuore grande', 'condizione': {'tipo': 'flag', 'npc': 47, 'bit': 1},
                               'fonte': 'mappa/studio/PROGETTO_F6.md:543; f6/motore.md:425-427'},
        'note_indizi': ["L'indizio del pezzo di mappa di Heftimus e il listino non cambiano (PROGETTO_F6.md par. 3.5): "
                        "la notizia costa sempre 20 monete, o 10."],
        'fonti': ['src/converse/A047_Heftimus.u6s:3-28, 61-63, 94-130', 'mappa/studio/_lavoro/f6/motore.md:409-427',
                  'mappa/studio/_lavoro/f6/critica_fedelta.md "M3"', 'mappa/studio/PROGETTO_F6.md:531-545, 1446-1451'],
        'misure': {'A047_Heftimus': [2165, 2342]},
    }

    out = {
        'descrizione': "F6.4, dialoghi prima meta': i tre fili scritti nei listati di mod/converse e in "
                       "traduzione/dialoghi.po (la colomba di Cove, 'Troppo tardi?', l'obolo a Heftimus), per "
                       "l'agente SITO: missioni e passi del catalogo, indizi, traguardi ('Fili ricuciti', 'Un cuore "
                       "grande'), righe del cronista. Le righe dei listati e del .po sono quelle di oggi: si rifa' con "
                       "f6/prove/f64/dialoghi-a/elenco_f64a.py.",
        'regole': "Karma nuovo una volta sola, dietro un bit che non si spegne (PROGETTO_F6.md par. 2.2, regola 4); "
                  "nessun karma tolto; oro dall'Avatar; nessun oggetto preso; parole chiave nuove di 4 lettere; "
                  "niente IF annidati; nessuno spoiler: le battute nuove escono solo a impresa fatta. In tutto questi "
                  "tre fili danno 12 punti (+5 Lazeena, +5 Fabbricante, +2 Heftimus).",
        'misure_nota': "byte di listato decompresso, prima e dopo, con f6/prove/builder/misura.py su una build "
                       "--out (limite DOS 10239, avviso 9700); totale dei 200 dialoghi 557899 -> 560224 con i soli "
                       "listati di questo lavoro",
        'fili': [colomba, fabbricante, obolo],
    }
    testo = json.dumps(out, ensure_ascii=False, indent=1) + '\n'
    dest = os.path.join(QUI, 'elenco.json')
    if '--controlla' in sys.argv:
        print('gia\' cosi\'' if os.path.exists(dest) and open(dest, encoding='utf-8').read() == testo else 'DIVERSO')
        return
    open(dest, 'w', encoding='utf-8').write(testo)
    print('scritto', dest)


if __name__ == '__main__':
    main()
