#!/usr/bin/env python3
"""F6.1: le voci del sito per il silenzio di Matt e le rune restituite (mappa/studio/PROGETTO_F6.md §3.1, §3.2, §2.3,
D3 a, D9 a, D10 a; bozze in mappa/studio/_lavoro/f6/missioni.md, appendice C, con le correzioni della revisione, §8,
e della F6.0b, §2.2 regola 2).

Scrive in mappa/web/dati/:
  catalogo.json  le missioni silenzio_matt (ordine 113) e rune_restituite (114) dopo fuochi_fatui, con «di chi è lo
                 stato» per passo (§2.3, per la F7); il passo missione_avatar/otto_rune «posseduto almeno una volta»;
                 i traguardi musica_nelle_mani, promessa_mantenuta, parola_d_onore e in_buone_mani (segreto) dopo
                 bugia_ariana; due ritocchi (collaudo dell'8/10): il passo runa_onore/runa «posseduto almeno una
                 volta» (anche dal bit 4 di Whitsaber, nel cronista) e la fonte del traguardo conservatorio con le
                 righe di oggi dei listati di Kenneth e di Ariana;
  indizi.json    gli otto indizi dei passi nuovi, in coda, e i ritocchi di missione_avatar/otto_rune e runa_onore/runa.

Le fonti citano le righe dei listati di mod/converse e delle parole chiave italiane di traduzione/dialoghi.po, cercate
qui nei file di oggi: i listati li scrive l'agente dei dialoghi, e un ritocco sposta le righe. Basta rilanciare lo script
(si ferma se un'istruzione attesa non c'e' piu'), poi il banco del cronista (banco_cronista.py) che le ricontrolla.
Il testo di partenza dei ritocchi e' quello di prima della F6.1 (prima/indizi.json, prima/catalogo.json): lo script
si puo' rilanciare quante volte si vuole, e da' sempre lo stesso risultato.

  dati_f61.py            dice che cosa cambierebbe (nessuna scrittura)
  dati_f61.py --scrivi   scrive catalogo.json e indizi.json (con l'indentazione di oggi)
"""
import argparse
import json
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
PROGETTO = os.path.abspath(os.path.join(QUI, *['..'] * 7))      # /data/claude/ultima6
DATI = os.path.join(PROGETTO, 'mappa', 'web', 'dati')
PRIMA = os.path.join(QUI, 'prima')
MOD = os.path.join(PROGETTO, 'mod', 'converse')
PO = os.path.join(PROGETTO, 'traduzione', 'dialoghi.po')
RUNE = list(range(242, 250))
avvisi = []


class Listato:
    """Le righe di un listato di mod/converse, per cercare le istruzioni da citare (numeri di riga da 1)."""
    def __init__(self, nome):
        self.nome = nome
        self.rel = 'mod/converse/%s.u6s' % nome
        self.righe = open(os.path.join(MOD, nome + '.u6s'), encoding='latin-1').read().split('\n')

    def etichetta(self, l):
        for i, r in enumerate(self.righe, 1):
            if r.strip() == l + ':':
                return i
        sys.exit('%s: manca l\'etichetta %s' % (self.rel, l))

    def riga(self, testo, dopo=None, prima=None):
        """La prima riga (fuori dai commenti) che contiene testo, dopo l'etichetta dopo e prima dell'etichetta prima."""
        da = self.etichetta(dopo) if dopo else 1
        a = self.etichetta(prima) if prima else len(self.righe) + 1
        for i in range(da, a):
            r = self.righe[i - 1]
            if not r.lstrip().startswith(';') and testo in r:
                return i
        sys.exit('%s: manca «%s»%s' % (self.rel, testo, ' dopo %s' % dopo if dopo else ''))

    def fine(self, l):
        """L'ultima riga del blocco che comincia all'etichetta l (prima dell'etichetta o del commento che segue)."""
        i = self.etichetta(l)
        while i < len(self.righe) and not re.match(r'^(L\d+:|;)', self.righe[i]):
            i += 1
        while i > 0 and not self.righe[i - 1].strip():
            i -= 1
        return i


def po_parole(ctx, msgid):
    """La riga del msgstr delle parole chiave italiane di un listato in dialoghi.po, e il msgstr; (None, None) se non
    c'e' ancora (la traduzione la scrive l'agente dei dialoghi)."""
    righe = open(PO, encoding='utf-8').read().split('\n')
    for i, r in enumerate(righe):
        if r == 'msgctxt "%s|parole"' % ctx and i + 2 < len(righe) and righe[i + 1] == 'msgid "%s"' % msgid:
            m = re.match(r'msgstr "(.*)"$', righe[i + 2])
            if m and m.group(1):
                return i + 3, m.group(1)
    avvisi.append('dialoghi.po: le parole %s di %s non sono ancora tradotte' % (msgid, ctx))
    return None, None


def po(*voci):
    """«; traduzione/dialoghi.po:N, M (le parole italiane «...»)» per le voci (ctx, msgid, [parole dette dall'indizio]), se
    la traduzione c'e' e ogni parola che l'indizio fa scrivere ha una chiave che ne e' l'inizio (cosi' risponde nei due
    motori: PROGETTO_F6.md §2.2, regola 1); '' se una traduzione manca ancora."""
    righe, dette = [], []
    for ctx, msgid, parole in voci:
        n, chiavi = po_parole(ctx, msgid)
        if n is None:
            return ''
        for w in parole:
            if not any(w.lower().startswith(k) for k in chiavi.split(',')):
                sys.exit('dialoghi.po:%d: nessuna delle parole di %s («%s») risponde a «%s»' % (n, ctx, chiavi, w))
        righe.append(str(n))
        dette += parole
    return '; traduzione/dialoghi.po:%s (%s)' % (', '.join(righe), ', '.join('«%s»' % w for w in dette))


def carica(nome, cartella=DATI):
    return json.load(open(os.path.join(cartella, nome), encoding='utf-8'))


def voci():
    """Le voci nuove e ritoccate, con le righe di oggi dei listati."""
    an, ti, ke = Listato('A015_Anya'), Listato('A026_Tiberius'), Listato('A011_Kenneth')
    ar, wh = Listato('A013_Ariana'), Listato('A076_Whitsaber')
    # Anya: le parole dell'originale, la promessa (L005), il grazie (L000 -> L230) e la torta (L235, L236)
    a_lavoro = an.riga('IF 32 VAR d3:144 EQ EVAL')
    a_marito, a_desid = an.riga('KEYWORDS "husb,matt"'), an.riga('KEYWORDS "acci,deaf,dumb,wish,sile"')
    a_si = an.riga('SETF d3:235 EVAL d3:1 EVAL', 'L005')
    a_bottega = an.riga('By day he keepeth his shop north of here', 'L005')
    a_grazie = an.riga('JUMP L230')
    a_bit4, a_karma = an.riga('SETF d3:235 EVAL d3:4 EVAL', 'L230'), an.riga('ADDKARMA d3:5 EVAL', 'L230')
    a_peso, a_bit5 = an.riga('CANCARRY d3:131', 'L236'), an.riga('SETF d3:235 EVAL d3:5 EVAL', 'L236')
    # Tiberius e Kenneth: le parole in testa al ciclo e il bit di Anya (L100)
    t_parole, t_bit = ti.riga('KEYWORDS "hear,deaf,matt"'), ti.riga('SETF d3:15 EVAL d3:2 EVAL', 'L100')
    k_parole, k_bit = ke.riga('KEYWORDS "matt,deaf,hear"'), ke.riga('SETF d3:15 EVAL d3:3 EVAL', 'L100')
    # Ariana: il saluto (L150), le parole, il coraggio (L201), la scena (L211), la runa (L003, L230, L240)
    r_saluto = ar.riga('IF d3:15 d3:3 FLAG', 'L150')
    r_papa, r_runa, r_retu = ar.riga('KEYWORDS "papa,fath,dad,matt"'), ar.riga('KEYWORDS "rune"'), ar.riga('KEYWORDS "retu"')
    r_lavoro = ar.riga('32 VAR d3:144 EQ', 'L201')
    r_promemoria = ar.riga('TEXT', 'L201')
    r_bit1 = ar.riga('SETF d3:235 EVAL d3:1 EVAL', 'L201')
    r_matt1, r_matt0 = ar.riga('SETF d3:14 EVAL d3:1 EVAL', 'L211'), ar.riga('SETF d3:14 EVAL 0 EVAL', 'L211')  # lo 0 (D7) deve esserci, fra il SETF 1 e l'ADDKARMA citati
    r_karma = ar.riga('ADDKARMA d3:5 EVAL', 'L211')
    r_promessa = ar.riga('SETF d3:235 EVAL d3:4 EVAL')
    r_chiede = ar.riga('d3:243 d3:0 OBJINPARTY', 'L003')
    r_via, r_bit2 = ar.riga('DELETE', 'L230'), ar.riga('SETF d3:235 EVAL d3:2 EVAL', 'L230')
    r_ripresta = ar.fine('L240')
    # Whitsaber: le parole, la runa (L190, L200, L220)
    w_runa, w_retu = wh.riga('KEYWORDS "rune"'), wh.riga('KEYWORDS "retu"')
    w_190, w_via, w_bit4 = wh.etichetta('L190'), wh.riga('DELETE', 'L200'), wh.riga('SETF d3:235 EVAL d3:4 EVAL', 'L200')
    w_ripresta = wh.fine('L220')
    for l, n, testo in ((ar, r_promemoria, 'Don\'t forget'), (an, a_grazie, 'L230')):
        if testo not in l.righe[n - 1]:
            sys.exit('%s:%d non e\' piu\' «%s»' % (l.rel, n, testo))

    po_anya = po(('A015_Anya', 'husb,matt', ['marito', 'Matt']),
                 ('A015_Anya', 'acci,deaf,dumb,wish,sile', ['desiderio', 'sordo', 'silenzio']))
    po_tib = po(('A026_Tiberius', 'hear,deaf,matt', ['Matt', 'sordo', 'udito']))
    po_ken = po(('A011_Kenneth', 'matt,deaf,hear', ['Matt', 'sordo']))
    po_papa = po(('A013_Ariana', 'papa,fath,dad,matt', ['papà', 'Matt']))
    po_runa_w = po(('A076_Whitsaber', 'rune', ['runa']), ('A076_Whitsaber', 'retu', ['restituire']))
    po_runa_a = po(('A013_Ariana', 'rune', ['runa']), ('A013_Ariana', 'retu', ['restituire']))

    def passo(id_, testo, npc, bit, stato_di, fonte):
        return {'id': id_, 'testo': testo, 'condizione': {'tipo': 'flag', 'npc': npc, 'bit': bit}, 'stato_di': stato_di,
                'fonte': fonte}

    silenzio = {
        'id': 'silenzio_matt',
        'titolo': 'Il silenzio di Matt',
        'tipo': 'secondaria',
        'ordine': 113,
        'luogo': 'Britain',
        'sintesi': "Anya, che gestisce la Taverna del Cinghiale Blu, ha un solo desiderio: che il marito Matt, sordomuto "
                   "da un incidente d'infanzia, senta suonare almeno una volta la figlia Ariana. Spera che tu conosca un "
                   "incantesimo capace di ridargli l'udito.",
        'passi': [
            passo('promessa', "Hai promesso ad Anya di cercare un modo per ridare l'udito a Matt.", 15, 1, 'giocatore',
                  '%s:%d, %d, %d (parole «marito» e «desiderio»; L005: SETF 1 al sì); src/converse/A015_Anya.u6s:46-61, '
                  '152-164' % (an.rel, a_marito, a_desid, a_si)),
            passo('tiberius', "Tiberius, il guaritore, ti ha detto che nessun incantesimo restituisce ciò che si è perso da "
                  "bambini; ma una sera alla taverna ha visto Matt battere il piede al tamburo di un trovatore, e ti ha "
                  "mandato dai bardi.", 15, 2, 'giocatore',
                  '%s:%d, %d (parole hear,deaf,matt, con il bit 1 di Anya; L100: SETF 2 di Anya); '
                  'src/converse/B080_Sionnach.u6s:3 (il trovatore col tamburo)' % (ti.rel, t_parole, t_bit)),
            passo('kenneth', "Kenneth ti ha svelato un segreto da bardo: con le mani sul legno del clavicembalo si sente "
                  "ogni nota. Ma per Matt deve suonare Ariana.", 15, 3, 'giocatore',
                  '%s:%d, %d (parole matt,deaf,hear, con il bit 2 di Anya; L100: SETF 3 di Anya)' % (ke.rel, k_parole, k_bit)),
            passo('coraggio', "Hai fatto coraggio ad Ariana: suonerà per suo padre alla taverna, la sera.", 13, 1, 'giocatore',
                  '%s:%d, %d (L150: con il bit 3 di Anya ne parla dopo il saluto; L201: SETF 1 al sì)'
                  % (ar.rel, r_saluto, r_bit1)),
            passo('musica', "Alla Taverna del Cinghiale Blu Ariana ha suonato 'Pietre' per Matt, con le mani del padre "
                  "posate sul clavicembalo. E lui l'ha sentita.", 14, 1, 'mondo',
                  '%s:%d, %d-%d (L201: al lavoro alla taverna, variabile 32 = 144; L211: SETF 1 e 0 di Matt, ADDKARMA 5); '
                  'mappa/web/dati/oggetti_0.json (clavicembalo 156 a 383,402,0)' % (ar.rel, r_lavoro, r_matt1, r_karma)),
            passo('grazie', "Anya ti ha detto grazie con le lacrime agli occhi, e ti ha preparato una torta.", 15, 4,
                  'giocatore', '%s:%d, %d-%d, %d-%d (L000 -> L230: SETF 4, ADDKARMA 5; L236: la torta 131 con CANCARRY, '
                  'NEW, SETF 5)' % (an.rel, a_grazie, a_bit4, a_karma, a_peso, a_bit5)),
        ]}
    rune = {
        'id': 'rune_restituite',
        'titolo': 'Le rune restituite',
        'tipo': 'secondaria',
        'ordine': 114,
        'luogo': 'Trinsic e Britain',
        # la sintesi si legge a ogni livello di spoiler, anche quando la missione si apre con la sola Compassione: niente
        # nomi ne' luoghi delle due rune, che sono le soluzioni di runa_onore e di «In buone mani» (collaudo dell'8/10)
        'sintesi': "Non tutte le rune si conquistano: alcune si hanno in prestito, e chi le custodisce confida di vederle "
                   "tornare. Quando una runa avuta in prestito non ti serve più, puoi riportarla a chi ne ha cura, e "
                   "fartela ridare se occorre.",
        'passi': [
            passo('onore', "Hai riportato la Runa dell'Onore a Lord Whitsaber, che la custodisce in casa sua.", 76, 4,
                  'giocatore', '%s:%d-%d (L200: DELETE dal portatore, OBJINPARTY, NEW nello zaino; SETF 4 e ADDKARMA 5 '
                  'la prima volta); src/converse/A076_Whitsaber.u6s:114-118' % (wh.rel, w_via, w_bit4)),
            passo('compassione', "Hai restituito la Runa della Compassione ad Ariana.", 13, 2, 'giocatore',
                  '%s:%d-%d (L230: DELETE dal portatore, OBJINPARTY, NEW nello zaino; SETF 2 e ADDKARMA 5 la prima volta)'
                  % (ar.rel, r_via, r_bit2)),
        ]}
    prima_cat = carica('catalogo.json', PRIMA)
    vecchio = next(p for p in prima_cat['quest'][0]['passi'] if p['id'] == 'otto_rune')
    otto_rune = {
        'id': 'otto_rune',
        'testo': 'Hai avuto fra le mani tutte le otto rune delle virtù.',
        'condizione': {'tipo': 'posseduti', 'obj': RUNE, 'min': 8},
        'fonte': vecchio['fonte'] + "; F6.1: possedute almeno una volta (mappa/cronista.py, posseduti_n() con la "
                 "memoria 'oggetti'), perché le rune dell'Onore e della Compassione si restituiscono (%s:%d, %s:%d)"
                 % (wh.rel, w_via, ar.rel, r_via)}

    def tr(id_, titolo, descrizione, segreto, condizione, fonte):
        return {'id': id_, 'titolo': titolo, 'descrizione': descrizione, 'categoria': 'virtù', 'segreto': segreto,
                'condizione': condizione, 'fonte': fonte}
    traguardi = [
        tr('musica_nelle_mani', 'Musica nelle mani', 'Fai sentire a Matt, sordo da bambino, la musica di sua figlia.', True,
           {'tipo': 'flag', 'npc': 14, 'bit': 1}, '%s:%d (L211: SETF 1 di Matt)' % (ar.rel, r_matt1)),
        tr('promessa_mantenuta', 'Promessa mantenuta',
           'Prometti ad Ariana di tornare ad ascoltarla, e ascoltala suonare per suo padre.', True,
           {'tipo': 'tutte', 'di': [{'tipo': 'flag', 'npc': 13, 'bit': 4}, {'tipo': 'flag', 'npc': 14, 'bit': 1}]},
           'src/converse/A013_Ariana.u6s:75-77 e %s:%d (bit 4 di Ariana, la promessa); %s:%d (L211: SETF 1 di Matt)'
           % (ar.rel, r_promessa, ar.rel, r_matt1)),
        tr('parola_d_onore', "Parola d'onore", "Riporta a Lord Whitsaber la Runa dell'Onore, quando non ti serve più.", False,
           {'tipo': 'flag', 'npc': 76, 'bit': 4},
           'src/converse/A076_Whitsaber.u6s:114-118; %s:%d (L200: SETF 4)' % (wh.rel, w_bit4)),
        tr('in_buone_mani', 'In buone mani', 'Restituisci ad Ariana la Runa della Compassione.', True,
           {'tipo': 'flag', 'npc': 13, 'bit': 2}, '%s:%d (L230: SETF 2)' % (ar.rel, r_bit2)),
    ]

    def dove(luogo, x, y, png, ore):
        return {'luogo': luogo, 'x': x, 'y': y, 'z': 0, 'png': png, 'ore': ore}
    agenda = lambda nome: 'mappa/web/dati/personaggi.json (agenda di %s)' % nome
    indizi = {
        'silenzio_matt/promessa': {
            'dove': dove('Britain', 379, 406, 15, "dalle 8 all'una"),
            'indizi': [
                "Alla Taverna del Cinghiale Blu c'è una moglie con un desiderio che nessuno ha saputo esaudire: chiedetele "
                "della sua famiglia.",
                "Anya, la locandiera del Cinghiale Blu, vorrebbe che il marito Matt sentisse suonare la figlia: chiedetele "
                "di Matt e del suo desiderio, e promettetele di provarci.",
                "Alla Taverna del Cinghiale Blu, nella parte orientale di Britain, parlate con Anya mentre lavora (dalle 8 "
                "all'una di notte; nella sua ora libera non dà retta): chiedete «marito» o «Matt», poi «desiderio» (o "
                "«sordo», «silenzio») e rispondete sì. Il no costa 5 di karma, ma la domanda si può rifare."],
            'fonte': 'src/converse/A015_Anya.u6s:9-15, 42-61, 152-164; %s:%d, %d, %d, %d (L005: SETF 1 al sì)%s; %s'
                     % (an.rel, a_lavoro, a_marito, a_desid, a_si, po_anya, agenda('Anya'))},
        'silenzio_matt/tiberius': {
            'dove': dove('Britain', 362, 364, 26, 'dalle 9 alle 21'),
            'indizi': [
                "Prima di cercare una magia, sentite chi cura Matt da quando era ragazzo.",
                "Chiedete a Tiberius, il guaritore di Britain, di Matt o della sua sordità.",
                "Cercate Tiberius: dalle 9 alle 18 nella sua bottega, a nord della Taverna del Cinghiale Blu (verso "
                "362,364), dalle 18 alle 21 a cena proprio alla taverna. Chiedetegli «Matt», «sordo» o «udito»: nessun "
                "incantesimo ridarà l'udito a Matt, ma vi manda dai bardi del Conservatorio, da Kenneth."],
            'fonte': '%s:%d, %d (con il bit 1 di Anya; L100: SETF 2 di Anya)%s; %s:%d (L005: «di giorno nella sua '
                     'bottega, qui a nord; la sera viene a cena da noi»); %s'
                     % (ti.rel, t_parole, t_bit, po_tib, an.rel, a_bottega, agenda('Tiberius'))},
        'silenzio_matt/kenneth': {
            'dove': dove('Britain', 289, 394, 11, 'dalle 7 alle 21'),
            'indizi': [
                "Chi vive di musica sa che non la si sente solo con le orecchie.",
                "Al Conservatorio chiedete di Matt a Kenneth, il maestro di Ariana.",
                "Al Conservatorio, a nord-ovest del centro di Britain, parlate con Kenneth (lì dalle 7 alle 19; dalle 19 "
                "alle 21 cena al castello) e chiedetegli «Matt» o «sordo»: vi spiega come far sentire la musica attraverso "
                "il legno del clavicembalo, e che a suonare deve essere Ariana."],
            'fonte': '%s:%d, %d (con il bit 2 di Anya; L100: SETF 3 di Anya)%s; %s'
                     % (ke.rel, k_parole, k_bit, po_ken, agenda('Kenneth'))},
        'silenzio_matt/coraggio': {
            'dove': dove('Britain', 290, 394, 13, 'dalle 8 alle 21'),
            'indizi': [
                "Il segreto del bardo non basta: la piccola musicista ha bisogno di coraggio.",
                "Parlate con Ariana: vi chiederà se può farcela. Incoraggiatela.",
                "Parlate con Ariana (al Conservatorio dalle 8 alle 19, alla Taverna del Cinghiale Blu dalle 19 alle 21): "
                "appena vi saluta vi parla di suo padre (oppure chiedete «papà» o «Matt»). Rispondete sì: se è già al "
                "lavoro alla taverna suona subito, altrimenti suonerà la sera. Se dite no non perdete nulla, e ve lo "
                "richiede la volta dopo."],
            'fonte': '%s:%d, %d, %d, %d (L150: con il bit 3 di Anya ne parla dopo il saluto, o con le parole di L250; L201: '
                     'al lavoro suona subito; SETF 1 al sì)%s; %s'
                     % (ar.rel, r_saluto, r_papa, r_lavoro, r_bit1, po_papa, agenda('Ariana'))},
        'silenzio_matt/musica': {
            'dove': dove('Britain', 378, 406, 13, 'dalle 19 alle 21'),
            'indizi': [
                "La sera, quando la bambina aiuta la madre alla taverna, è il momento della musica.",
                "Fra le 19 e le 21 parlate con Ariana alla Taverna del Cinghiale Blu.",
                "Fra le 19 e le 21, quando Ariana è arrivata dal Conservatorio alla Taverna del Cinghiale Blu (il "
                "clavicembalo è a 383,402), parlatele: prende il padre per mano e suona per lui. Il karma sale di 5. "
                "Prima delle 19, o mentre è ancora per strada, vi ricorda solo l'appuntamento. In ScummVM, se l'aspettate "
                "in taverna da prima delle 19 con l'angolo del clavicembalo sotto gli occhi, Ariana non arriva: fate qualche "
                "passo finché quell'angolo esce dallo schermo (ne bastano tre verso est) e lei è subito al suo posto."],
            'fonte': '%s:%d, %d, %d-%d (L201: al lavoro, variabile 32 = 144, se no il promemoria; L211: SETF 1 e 0 di Matt, '
                     'ADDKARMA 5); mappa/web/dati/personaggi.json (agenda di Ariana: alle 19 lavoro 144 a 378,406); '
                     'mappa/web/dati/oggetti_0.json (clavicembalo 156 a 383,402,0); mappa/manuale/motori.json, riga '
                     'agende-arrivo (ScummVM, F6.1)'
                     % (ar.rel, r_lavoro, r_promemoria, r_matt1, r_karma)},
        'silenzio_matt/grazie': {
            'dove': dove('Britain', 379, 406, 15, "dalle 8 all'una"),
            'indizi': [
                "Una moglie e madre vorrà ringraziarvi.",
                "Tornate da Anya alla Taverna del Cinghiale Blu mentre lavora.",
                "Parlate con Anya alla Taverna del Cinghiale Blu (dalle 8 all'una di notte): vi ringrazia, il karma sale "
                "di 5 e vi regala una torta. Se l'Avatar non può portarla, ve la tiene da parte: tornate con lo zaino "
                "meno pieno."],
            'fonte': '%s:%d, %d, %d-%d, %d-%d (al lavoro; L000 -> L230: SETF 4, ADDKARMA 5; L236: la torta 131 con '
                     'CANCARRY dell\'Avatar, NEW, SETF 5; se no L235 la tiene da parte); %s'
                     % (an.rel, a_lavoro, a_grazie, a_bit4, a_karma, a_peso, a_bit5, agenda('Anya'))},
        'rune_restituite/onore': {
            'dove': dove('Trinsic', 410, 739, 76, 'dalle 9 alle 19'),
            'indizi': [
                "Anche un'altra runa si riceve in prestito, e chi la custodisce confida di vederla tornare.",
                "Quando non vi serve più, riportate la Runa dell'Onore a Lord Whitsaber.",
                "Con la Runa dell'Onore nella compagnia (può portarla chiunque della compagnia), parlate con Lord "
                "Whitsaber a Trinsic (sveglio dalle 9 alle 19; la mattina accanto al piedistallo, verso 410,739), "
                "chiedete «runa» o «restituire» e rispondete sì. La tiene in casa e ve la ripresta se gliela chiedete. "
                "Il karma sale di 5 la prima volta."],
            'fonte': 'src/converse/A076_Whitsaber.u6s:114-118; %s:%d, %d, %d-%d (L190; L200: DELETE dal portatore, '
                     'OBJINPARTY, NEW; SETF 4 e ADDKARMA 5 la prima volta; L220 la ripresta)%s; %s'
                     % (wh.rel, w_runa, w_retu, w_190, w_ripresta, po_runa_w, agenda('Whitsaber'))},
        'rune_restituite/compassione': {
            'dove': dove('Britain', 290, 394, 13, 'dalle 8 alle 21'),
            'indizi': [
                "Anche un'altra runa si riceve in prestito, e si può restituire quando non serve più.",
                "Quando non vi serve più, riportate la Runa della Compassione ad Ariana.",
                "Con la Runa della Compassione nella compagnia (può portarla chiunque della compagnia), parlate con Ariana "
                "(al Conservatorio dalle 8 alle 19, alla Taverna del Cinghiale Blu dalle 19 alle 21), chiedete «runa» o "
                "«restituire» e rispondete sì. Ve la ripresta se vi serve ancora. Il karma sale di 5 la prima volta."],
            'fonte': '%s:%d, %d, %d, %d-%d (L003: con la runa data, bit 6, e nella compagnia; L230: DELETE dal portatore, '
                     'OBJINPARTY, NEW; SETF 2 e ADDKARMA 5 la prima volta; L240 la ripresta)%s; %s'
                     % (ar.rel, r_runa, r_retu, r_chiede, r_via, r_ripresta, po_runa_a, agenda('Ariana'))},
    }
    prima_ind = carica('indizi.json', PRIMA)
    ritocchi = {}
    v = json.loads(json.dumps(prima_ind['missione_avatar/otto_rune']))
    v['indizi'][2] += (" Non serve averle tutte insieme: conta averle avute almeno una volta, e quelle dell'Onore e della "
                       "Compassione si possono restituire e farsi ridare.")
    v['fonte'] += "; mappa/cronista.py (posseduti_n(): le rune possedute almeno una volta, F6.1)"
    # F6.2: f6/prove/f62/sito/dati_f62.py aggiunge a questo indizio «Lord British vorrà vederle» (R01, D16 a), in coda al
    # terzo indizio e alla fonte: si tiene com'e', cosi' i due generatori si rilanciano in qualunque ordine (9/10/2026)
    oggi = carica('indizi.json').get('missione_avatar/otto_rune') or {}
    terzo = (oggi.get('indizi') or ['', '', ''])[2]
    i = terzo.find(" Lord British, però, vorrà vederle")
    if i >= 0:
        v['indizi'][2] += terzo[i:]
    j = (oggi.get('fonte') or '').find('(F6.2, R01:')
    if j >= 0:
        v['fonte'] += oggi['fonte'][oggi['fonte'].rfind('; ', 0, j):]
    ritocchi['missione_avatar/otto_rune'] = v
    v = json.loads(json.dumps(prima_ind['runa_onore/runa']))
    vecchia = 'Secondo Lord Whitsaber, la cosa onorevole è restituirla quando non vi servirà più.'
    if not v['indizi'][2].endswith(vecchia):
        sys.exit('runa_onore/runa: il terzo indizio di prima non finisce con «%s»' % vecchia)
    v['indizi'][2] = v['indizi'][2][:-1] + ': riportatela a lui e chiedetegli della runa, la terrà in casa pronta per voi.'
    v['fonte'] += '; %s:%d-%d (F6.1: la riporta e la ripresta)' % (wh.rel, w_190, w_ripresta)
    ritocchi['runa_onore/runa'] = v
    # ritocchi del catalogo, dal testo di prima della F6.1 (prima/catalogo.json)
    ritocchi_cat = {}
    # runa_onore/runa: posseduta almeno una volta, come otto_rune. Il cronista mette la 247 nella memoria 'oggetti' anche
    # dal bit 4 di Whitsaber (RUNE_DAI_FLAG): nell'originale chi la prende e la riporta fra due salvataggi non la mostra in
    # nessun inventario. Niente condizione 'flag' qui: la pagina dei Personaggi legherebbe il passo a Whitsaber
    # (personaggi.js, flagNellaCondizione()), che non e' chi la da'
    vecchio = next(p for q in prima_cat['quest'] if q['id'] == 'runa_onore' for p in q['passi'] if p['id'] == 'runa')
    if vecchio['condizione'] != {'tipo': 'oggetto', 'obj': 247}:
        sys.exit('runa_onore/runa: la condizione di prima non e\' piu\' l\'oggetto 247')
    v = json.loads(json.dumps(vecchio))
    v['condizione'] = {'tipo': 'posseduti', 'obj': [247], 'min': 1}
    v['fonte'] += ("; F6.1: posseduta almeno una volta, perché si riporta a Whitsaber (%s:%d-%d); anche dal suo bit 4 "
                   "(mappa/cronista.py, RUNE_DAI_FLAG), per l'originale fra due salvataggi" % (wh.rel, w_via, w_bit4))
    ritocchi_cat['quest:runa_onore/runa'] = v
    # conservatorio: il bit 0 (conosciuto) di Kenneth e di Ariana lo accendono oggi i listati di mod/converse (la F6.1 ha
    # spostato le righe di Kenneth, e Ariana prima della F6.1 non aveva un listato in mod/); Nan resta l'originale
    k0, r0 = ke.riga('SETF d3:235 EVAL 0 EVAL'), ar.riga('SETF d3:235 EVAL 0 EVAL')
    for rel, n in (('src/converse/A012_Nan.u6s', 12), ('src/converse/A013_Ariana.u6s', 14)):
        riga = open(os.path.join(PROGETTO, rel), encoding='latin-1').read().split('\n')[n - 1]
        if 'SETF d3:235 EVAL 0 EVAL' not in riga:
            sys.exit('%s:%d non e\' piu\' il SETF 0' % (rel, n))
    v = json.loads(json.dumps(next(t for t in prima_cat['traguardi'] if t['id'] == 'conservatorio')))
    v['fonte'] = '%s:%d; src/converse/A012_Nan.u6s:12; %s:%d (src/converse/A013_Ariana.u6s:14 nell\'originale)' % (
        ke.rel, k0, ar.rel, r0)
    ritocchi_cat['traguardi:conservatorio'] = v
    return [silenzio, rune], otto_rune, traguardi, indizi, ritocchi, ritocchi_cat


def applica(cat, ind, missioni, otto_rune, traguardi, indizi, ritocchi, ritocchi_cat):
    nuove = {m['id'] for m in missioni}
    quest = [q for q in cat['quest'] if q['id'] not in nuove]
    i = next(k for k, q in enumerate(quest) if q['id'] == 'fuochi_fatui') + 1
    cat['quest'] = quest[:i] + missioni + quest[i:]
    ma = next(q for q in cat['quest'] if q['id'] == 'missione_avatar')
    ma['passi'] = [otto_rune if p['id'] == 'otto_rune' else p for p in ma['passi']]
    ids = {t['id'] for t in traguardi}
    tr = [t for t in cat['traguardi'] if t['id'] not in ids]
    i = next(k for k, t in enumerate(tr) if t['id'] == 'bugia_ariana') + 1
    cat['traguardi'] = tr[:i] + traguardi + tr[i:]
    for k, v in ritocchi_cat.items():
        dove, chi = k.split(':')
        if dove == 'quest':
            q = next(x for x in cat['quest'] if x['id'] == chi.split('/')[0])
            q['passi'] = [v if p['id'] == chi.split('/')[1] else p for p in q['passi']]
        else:
            cat['traguardi'] = [v if t['id'] == chi else t for t in cat['traguardi']]
    fuori = dict((k, v) for k, v in ind.items() if k not in indizi)
    for k, v in ritocchi.items():
        fuori[k] = v
    fuori.update(indizi)
    return cat, fuori


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--scrivi', action='store_true', help='scrive catalogo.json e indizi.json')
    a = ap.parse_args()
    missioni, otto_rune, traguardi, indizi, ritocchi, ritocchi_cat = voci()
    pc, pi = os.path.join(DATI, 'catalogo.json'), os.path.join(DATI, 'indizi.json')
    cat, ind = applica(carica('catalogo.json'), carica('indizi.json'), missioni, otto_rune, traguardi, indizi, ritocchi,
                       ritocchi_cat)
    testo_c = json.dumps(cat, ensure_ascii=False, indent=1)               # catalogo.json: senza a capo in fondo
    testo_i = json.dumps(ind, ensure_ascii=False, indent=1) + '\n'        # indizi.json: con
    for m in missioni:
        for p in m['passi']:
            print('%s/%s: %s' % (m['id'], p['id'], p['fonte']))
    for t in traguardi:
        print('%s: %s' % (t['id'], t['fonte']))
    for k, v in ritocchi_cat.items():
        print('catalogo %s: %s' % (k, v['fonte']))
    for k in list(indizi) + list(ritocchi):
        print('indizi %s: %s' % (k, (indizi.get(k) or ritocchi.get(k))['fonte']))
    for x in avvisi:
        print('AVVISO: ' + x)
    for p, t in ((pc, testo_c), (pi, testo_i)):
        uguale = open(p, encoding='utf-8').read() == t
        print('%s: %s' % (os.path.basename(p), 'gia\' cosi\'' if uguale else 'da scrivere' if not a.scrivi else 'scritto'))
        if a.scrivi and not uguale:
            tmp = p + '.tmp'
            with open(tmp, 'w', encoding='utf-8') as f:
                f.write(t)
            os.replace(tmp, p)
    return 0


if __name__ == '__main__':
    sys.exit(main())
