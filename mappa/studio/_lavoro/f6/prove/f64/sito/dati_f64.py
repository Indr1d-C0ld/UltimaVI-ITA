#!/usr/bin/env python3
"""F6.4: le voci del sito per le sei piccole missioni nuove (i fili sciolti) e per l'obolo a Heftimus
(mappa/studio/PROGETTO_F6.md §3.4 «Nel portale», §3.5 «Nel sito», §2.3, D20-D28 tutte a; disegno in
mappa/studio/_lavoro/f6/fili.md:75-239 e 349-352, motore.md:409-459, con le correzioni della revisione, §3.4 e §8).

Scrive in mappa/web/dati/:
  catalogo.json  le sei missioni secondarie, dall'ordine 115, subito dopo rune_restituite: colomba_di_cove (115),
                 troppo_tardi (116), fiori_per_beyvin (117), carta_di_nathaniel (118), demone_del_deserto (119),
                 due_sorelle (120); due o tre passi ciascuna, sui bit che i listati accendono davvero, con «di chi è lo
                 stato» per passo (stato_di, §2.3: per la F7). I traguardi «Fili ricuciti» (fili_ricuciti: i sei bit
                 che chiudono le sei missioni) e «Un cuore grande» (un_cuore_grande: bit 1 di Heftimus, PNG 47, D28 a),
                 subito dopo quelli delle reazioni;
  indizi.json    gli indizi a tre livelli dei passi delle sei missioni, subito prima di quelli della F6.1 (che
                 f6/prove/f61/cronista/dati_f61.py rimette sempre in coda), con il posto e le ore dall'agenda del
                 personaggio (mappa/web/dati/personaggi.json). Karina ha i giorni della settimana con la regola delle
                 agende del sito (U6.Agenda di mappa/web/assets/comune.js, qui in agenda_voce()); Manrel non nomina la
                 runa ne' la cripta prima dell'indizio esplicito (§3.4, D22 a).

Una missione entra solo quando i listati (mod/converse, se no src/converse, come la build) accendono tutti i suoi
bit: quelli nuovi della F6.4 li scrivono gli agenti dei dialoghi, in parallelo. Finche' un bit nuovo non c'e', la
missione e i suoi indizi restano fuori (lo si dice), e «Fili ricuciti» entra solo con tutte e sei, «Un cuore grande»
solo col bit 1 di Heftimus acceso da mod/converse/A047_Heftimus.u6s. Le fonti citano le righe dei listati di oggi: il
SETF del bit, le parole chiave che portano al blocco (cercate nel listato, risalendo dai JUMP), il karma del blocco, e
le righe delle parole italiane di traduzione/dialoghi.po. Le parole che un indizio fa scrivere devono rispondere
davvero: si controlla che il .po dia, per quella riga KEYWORDS, una chiave che ne e' l'inizio (PROGETTO_F6.md §2.2,
regola 1); se no lo script si ferma e dice le chiavi che ci sono. Se gli agenti dei dialoghi hanno scritto i loro
elenchi (prove/f64/dialoghi-a/elenco.json, dialoghi-b/elenco.json), i PNG e i bit che vi compaiono si confrontano con
quelli del piano (solo avvisi: il formato e' il loro).

Si rilancia con dati_f61.py e dati_f62.py in qualunque ordine: le voci della F6.4 si tolgono e si rimettono sempre allo
stesso posto (missioni dopo rune_restituite, traguardi dopo l'ultimo delle reazioni, indizi prima di quelli della F6.1),
e i due generatori di prima toccano solo le loro. Dopo: mappa/strumenti/genera_album.py e il banco del cronista
(f6/prove/f61/cronista/banco_cronista.py, gruppo F6.4). Il cronista non cambia: le condizioni sono 'flag', 'tutte',
'una' e 'oggetto', che conosce gia'.

  dati_f64.py                          che cosa cambierebbe (nessuna scrittura)
  dati_f64.py --scrivi                 scrive catalogo.json e indizi.json (stessa indentazione di oggi)
  dati_f64.py --mod DIR --po FILE --web DIR --elenco F...   altri listati, .po, sito, elenchi (prove con listati finti:
                                       finto_f64.py)
  dati_f64.py --parole                 elenca anche le parole chiave nuove dei listati toccati (inglese e .po)
"""
import argparse
import json
import math
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
PROGETTO = os.path.abspath(os.path.join(QUI, *['..'] * 7))      # /data/claude/ultima6
sys.path.insert(0, os.path.join(PROGETTO, 'tools'))
import u6po            # noqa: E402

SRC = os.path.join(PROGETTO, 'src', 'converse')
ELENCHI = [os.path.join(QUI, '..', 'dialoghi-a', 'elenco.json'), os.path.join(QUI, '..', 'dialoghi-b', 'elenco.json')]
DOPO_MISSIONE = 'rune_restituite'                      # le missioni nuove vanno subito dopo (ordine 114)
PRIMA_DEGLI_INDIZI = 'silenzio_matt/promessa'          # il primo indizio della F6.1, che dati_f61.py tiene in coda
# i traguardi nuovi vanno dopo l'ultimo di questi che c'e' (quelli delle reazioni, F6.2-F6.3; poi la F6.1)
DOPO_TRAGUARDO = ('un_gargoyle_a_corte', 'le_malelingue', 'skara_brae_ricorda', 'sulla_bocca_di_tutti', 'in_buone_mani')
DORME = 0x91
avvisi = []


# ----- le agende, con la regola del sito (U6.Agenda, mappa/web/assets/comune.js) -------------------------------------
def agenda_voci(agenda):
    """agendaVoci(): le voci valide, in ordine d'ora e, a parita' d'ora, nell'ordine del file."""
    v = [(x, i) for i, x in enumerate(agenda or []) if isinstance(x, list) and len(x) >= 6 and 0 <= x[0] < 24]
    return [x for x, _ in sorted(v, key=lambda t: (t[0][0], t[1]))]


def agenda_voce(agenda, ora, settimana, regola):
    """agendaVoce(): la voce che vale all'ora ora (0-23) del giorno settimana (1-7) con la regola 'dos' o 'scummvm'.
    Nell'originale valgono a ogni ora solo le voci di quell'ora col giorno 0 o con quello di oggi, e senza voce si resta dove
    si e': si torna indietro ora per ora fino all'ultima voce che valeva. In ScummVM l'ultima voce che comincia entro
    l'ora, senza guardare il giorno, e prima della prima l'ultima."""
    voci = agenda_voci(agenda)
    if not voci:
        return None
    if regola == 'scummvm':
        scelta = voci[-1]
        for v in voci:
            if v[0] <= ora:
                scelta = v
        return scelta
    g, h = settimana, ora
    for _ in range(7 * 24):
        scelta = None
        for v in voci:
            if v[0] == h and (not v[1] or v[1] == g):
                scelta = v
        if scelta:
            return scelta
        h -= 1
        if h < 0:
            h, g = 23, 7 if g == 1 else g - 1
    return None


def da_ora(h):
    return {0: 'da mezzanotte', 1: "dall'una", 12: 'da mezzogiorno'}.get(h, 'dalle %d' % h)


def a_ora(h):
    return {0: 'a mezzanotte', 1: "all'una", 12: 'a mezzogiorno'}.get(h, 'alle %d' % h)


def fascia(da, a):
    """«dalle 10 all'una», come la legge fasceOrarie() di diario.js."""
    return '%s %s' % (da_ora(da), a_ora(a))


def ore_sveglio(p):
    """Le ore in cui p (una voce di personaggi.json, agenda senza giorni) non dorme, a parole: «dalle 10 all'una»."""
    voci = agenda_voci(p.get('agenda'))
    if any(v[1] for v in voci):
        sys.exit('PNG %s: agenda col giorno della settimana, le ore si scrivono a mano' % p['id'])
    sveglio = [agenda_voce(voci, h, 1, 'dos')[2] != DORME for h in range(24)]
    if all(sveglio):
        return None
    tratti = []
    for h in range(24):
        if sveglio[h] and not sveglio[(h - 1) % 24]:
            j = h
            while sveglio[j % 24]:
                j += 1
            tratti.append((h, j % 24))
    return ' e '.join(fascia(a, b) for a, b in tratti)


CITTA = {'Britain', 'Trinsic', 'Yew', 'Minoc', 'Moonglow', 'Jhelom', 'Skara Brae', 'New Magincia', "Buc's Den", 'Cove',
         'Paws', "Serpent's Hold"}


def zona(luoghi, x, y, z):
    """Il luogo di luoghi.json in cui cade una casella (il piu' vicino in proporzione alla sua zona, 80 caselle per le
    citta' e 20 per il resto), come zona() di diario.js e del cronista; None fuori."""
    meglio, dist = None, None
    for l in luoghi:
        if l.get('z') != z:
            continue
        d = math.hypot(l['x'] - x, l['y'] - y) / (80 if l['en'] in CITTA else 20)
        if d <= 1 and (dist is None or d < dist):
            meglio, dist = l, d
    return meglio


def settimana_degli_zingari(p, luoghi):
    """Dove sta, nell'originale, un PNG con le voci legate al giorno della settimana (gli zingari), per tratti della settimana:
    [(giorno, ora d'inizio, giorno, ora di fine, voce)], dal primo cambio di posto della settimana; e la voce che vale
    sempre in ScummVM, se una sola. Con la regola del sito (agenda_voce, U6.Agenda)."""
    ore = [(g, h) for g in range(1, 8) for h in range(24)]
    posto = [tuple(agenda_voce(p['agenda'], h, g, 'dos')[3:6]) for g, h in ore]
    voce = [agenda_voce(p['agenda'], h, g, 'dos') for g, h in ore]
    cambi = [i for i in range(168) if posto[i] != posto[i - 1]]
    tratti = []
    for k, i in enumerate(cambi):
        j = cambi[(k + 1) % len(cambi)]
        tratti.append((ore[i][0], ore[i][1], ore[j][0], ore[j][1], voce[i]))
    svm = {tuple(agenda_voce(p['agenda'], h, g, 'scummvm')[3:6]) for g, h in ore}
    return tratti, (svm.pop() if len(svm) == 1 else None)


def testo_settimana(p, luoghi):
    """Il testo dell'indizio per gli zingari: i posti della settimana nell'originale, come si conta il giorno, e ScummVM."""
    tratti, svm = settimana_degli_zingari(p, luoghi)
    if not tratti or len({t[1] for t in tratti} | {t[3] for t in tratti}) != 1:
        sys.exit('PNG %s: l\'agenda non cambia posto sempre alla stessa ora: il testo va riscritto' % p['id'])
    ora = tratti[0][1]
    parti = []
    for g1, _, g2, _, v in tratti:
        l = zona(luoghi, v[3], v[4], v[5])
        dove = (l['arrivo'] if l else 'a %d,%d' % (v[3], v[4])) + ' (verso %d,%d)' % (v[3], v[4])
        dopo = ' della settimana dopo' if g2 <= g1 else ''
        parti.append('%s dal %dº al %dº giorno%s' % (dove, g1, g2, dopo))
    testo = ('Gli zingari cambiano posto %s, secondo il giorno della settimana: nell'originale stanno %s. Il 1º, l\'8, il 15 e il '
             '22 di ogni mese sono il 1º giorno della settimana. Non aspettateli sul posto %s del cambio: nell'originale chi '
             'viene da così lontano, se la compagnia è già lì, può non arrivare.' % (
                 a_ora(ora), ', '.join(parti[:-1]) + ' e ' + parti[-1] if len(parti) > 1 else parti[0],
                 'al mezzogiorno' if ora == 12 else 'all\'ora'))
    if svm:
        l = zona(luoghi, svm[0], svm[1], svm[2])
        testo += ' In ScummVM, per ora, il giorno non conta: stanno sempre %s.' % (l['arrivo'] if l else 'a %d,%d' % svm[:2])
    return testo


# ----- i listati ------------------------------------------------------------------------------------------------------
SETF = re.compile(r'^\s*SETF (?:d3:)?(\d+) EVAL (?:d3:)?(\d+) EVAL\s*$')
KEYWORDS = re.compile(r'^\s*KEYWORDS "([^"]*)"\s*$')


class Listato:
    """Le righe di un listato (numeri da 1), con il PNG del SIDENT e il percorso relativo al progetto."""
    def __init__(self, percorso, mod):
        self.percorso, self.mod = percorso, mod
        self.nome = os.path.basename(percorso)[:-4]
        rel = os.path.relpath(percorso, PROGETTO)
        self.rel = rel if not rel.startswith('..') else percorso
        self.righe = open(percorso, encoding='latin-1').read().split('\n')
        m = next((re.match(r'\s*SIDENT (\d+) "', r) for r in self.righe if 'SIDENT' in r), None)
        self.npc = int(m.group(1)) if m else None

    def codice(self, i):
        r = self.righe[i - 1]
        return '' if r.lstrip().startswith(';') else r.strip()

    def n(self):
        return len(self.righe)

    def etichetta(self, l):
        return next((i for i in range(1, self.n() + 1) if self.codice(i) == l + ':'), None)

    def setf(self, npc, bit):
        """Le righe dei SETF del bit (d3:235 e' il PNG del listato)."""
        fuori = []
        for i in range(1, self.n() + 1):
            m = SETF.match(self.codice(i))
            if m and (self.npc if int(m.group(1)) == 235 else int(m.group(1))) == npc and int(m.group(2)) == bit:
                fuori.append(i)
        return fuori

    def parole(self, i):
        m = KEYWORDS.match(self.codice(i))
        return m.group(1) if m else None

    def chiavi_che_portano(self, riga, profondita=4):
        """Le righe KEYWORDS da cui si arriva alla riga: risalendo, la prima riga KEYWORDS sopra di lei nello stesso
        tratto (fino all'etichetta che apre il tratto), e per un tratto che comincia con un'etichetta le righe KEYWORDS
        dei JUMP (o delle cadute) che ci portano, a ritroso fino a profondita. Le risposte di ASKC ("y", "n") non
        contano come parole: si risale oltre."""
        fuori, viste, coda = [], set(), [(riga, 0)]
        while coda:
            r, d = coda.pop()
            if (r, d) in viste or d > profondita:
                continue
            viste.add((r, d))
            i = r
            while i > 1:
                i -= 1
                c = self.codice(i)
                k = self.parole(i)
                if k is not None and k not in ('y', 'n', 'a,y', '*') and not re.fullmatch(r'[a-z]', k):
                    fuori.append(i)
                    break
                if k is not None and k == '*':
                    break
                m = re.match(r'^(L\d+):$', c)
                if m:
                    salti = [j for j in range(1, self.n() + 1) if self.codice(j) == 'JUMP ' + m.group(1)]
                    for j in salti:
                        coda.append((j, d + 1))
                    # si cade nell'etichetta dalla riga sopra, se non e' un salto o un BYE
                    if i > 1 and not re.match(r'^(JUMP|BYE)\b', self.codice(i - 1) or 'x'):
                        coda.append((i, d + 1))
                    break
        return sorted(set(fuori))

    def blocco(self, riga):
        """Il tratto della riga: dall'IF che la contiene (o dall'etichetta, dalla riga KEYWORDS) all'ENDIF, al JUMP o
        al BYE che lo chiude."""
        se = riga
        while se > 1 and not re.match(r'^(IF |L\d+:|KEYWORDS )', self.codice(se)):
            se -= 1
        fine = riga
        while fine < self.n() and not re.match(r'^(ENDIF|JUMP |BYE|L\d+:)', self.codice(fine)):
            fine += 1
        return se, fine

    def karma(self, riga):
        """L'ADDKARMA o il SUBKARMA del tratto della riga: (+n o -n, riga) o None."""
        se, fine = self.blocco(riga)
        for i in range(se, fine + 1):
            m = re.match(r'^(ADD|SUB)KARMA (?:d3:)?(\d+) EVAL$', self.codice(i))
            if m:
                return (int(m.group(2)) * (1 if m.group(1) == 'ADD' else -1), i)
        return None


class Listati:
    """I listati della build: mod/converse prevale su src/converse, per nome di file."""
    def __init__(self, mod):
        self.per_nome = {}
        for cartella, e_mod in ((SRC, False), (mod, True)):
            if not os.path.isdir(cartella):
                continue
            for f in sorted(os.listdir(cartella)):
                if f.endswith('.u6s'):
                    self.per_nome[f[:-4]] = Listato(os.path.join(cartella, f), e_mod)
        self.indice = {}
        for l in self.per_nome.values():
            for i in range(1, l.n() + 1):
                m = SETF.match(l.codice(i))
                if m:
                    chi = l.npc if int(m.group(1)) == 235 else int(m.group(1))
                    self.indice.setdefault((chi, int(m.group(2))), []).append((l, i))

    def __getitem__(self, nome):
        return self.per_nome[nome]

    def di(self, npc):
        """Il listato del PNG npc."""
        return next((l for l in self.per_nome.values() if l.npc == npc), None)

    def setf(self, npc, bit):
        return self.indice.get((npc, bit), [])


# ----- il .po ----------------------------------------------------------------------------------------------------------
class Po:
    def __init__(self, percorso):
        self.percorso = percorso
        rel = os.path.relpath(percorso, PROGETTO)
        self.rel = rel if not rel.startswith('..') else percorso
        self.voci = u6po.read(percorso)
        self.righe = {}
        righe = open(percorso, encoding='utf-8').read().split('\n')
        for i, r in enumerate(righe):
            m = re.match(r'msgctxt "(\w+\|parole)"$', r)
            if m and i + 2 < len(righe):
                k = re.match(r'msgid "(.*)"$', righe[i + 1])
                if k:
                    self.righe[(m.group(1), k.group(1))] = i + 3        # la riga del msgstr, da 1

    def chiavi(self, nome, inglese):
        """Le chiavi italiane di una riga KEYWORDS (msgstr vuoto: restano le inglesi, come fa la build) e la riga del
        msgstr, o None se la voce non c'e' ancora."""
        e = self.voci.get((nome + '|parole', inglese))
        if e is None:
            return None, None
        return (e.msgstr or inglese), self.righe.get((nome + '|parole', inglese))


def risponde(chiavi, parola):
    """La parola scritta dal giocatore risponde a una delle chiavi: nei due motori, la chiave intera e' l'inizio della
    parola (ScummVM) e le prime quattro lettere della chiave sono l'inizio della parola (DOS)."""
    w = parola.lower()
    return any(k and w.startswith(k.lower()) for k in chiavi.split(','))


# ----- il piano ---------------------------------------------------------------------------------------------------------
def flag(npc, bit):
    return {'tipo': 'flag', 'npc': npc, 'bit': bit}


def P(id_, testo, cond, stato_di, nuovi=(), stato_nota=None):
    """Un passo: la condizione, «di chi è lo stato» (§2.3), i bit nuovi della F6.4 (che solo un listato di
    mod/converse puo' accendere)."""
    return {'id': id_, 'testo': testo, 'condizione': cond, 'stato_di': stato_di, 'stato_nota': stato_nota,
            'nuovi': list(nuovi)}


# Il tesoro di Hawkins, come lo riconosce Sylaina: la tavola d'argento 389 nella compagnia, oppure il bit 4 di Homer (il
# mantello consegnato), i passi «tesoro» e «mantello» di mappa_strappata. Il disegno (fili.md:156-164) contava anche il
# mantello di tempesta 81, ma nel mondo ce ne sono altri due (233,131,0 e 180,211,4): l'agente dei dialoghi l'ha tolto
# (mod/converse/B048_Sylaina.u6s, commento in testa; regola 5 del §2.2). Il passo del sito ha la condizione che il
# listato scrive davvero (condizione_tesoro()): se cambia, si avvisa.
TESORO = {'tipo': 'una', 'di': [{'tipo': 'oggetto', 'obj': 389}, flag(116, 4)]}

# Il primo passo di due missioni, «Hai conosciuto...»: il bit 0 lo accende solo la parola «nome» (A019_Lazeena.u6s:30,
# sotto KEYWORDS "name" a :25; B035_Karina.u6s:89, in L001, a cui porta solo KEYWORDS "name" a :21-23), ma la chiusura
# non lo chiede: Lazeena a «arta» (:56, poi L100 a :112-121), Karina al sì dopo «sorella» o «penumbra» (:43, :46, poi
# :109-114). Chi chiude il filo senza aver chiesto il nome l'ha conosciuta lo stesso: il passo vale anche col bit di
# chiusura, come il tesoro qui sopra (correzione del collaudo F6.4, 9/10/2026: senza, le missioni restavano 2 su 3).
CONOSCIUTA_LAZEENA = {'tipo': 'una', 'di': [flag(19, 0), flag(19, 1)]}
CONOSCIUTA_KARINA = {'tipo': 'una', 'di': [flag(134, 0), flag(134, 1)]}

# Le sei missioni (§3.4, fili.md §4.1-4.6, §9): testi del sito al «tu», senza il genere dell'Avatar (§2.2 regola 10);
# la sintesi si legge a ogni livello di spoiler, quindi non dice le soluzioni.
MISSIONI = [
    {'id': 'colomba_di_cove', 'titolo': 'La Colomba di Cove', 'ordine': 115, 'luogo': 'Britain e Cove',
     'sintesi': "Lazeena, la cantastorie della Taverna del Cinghiale Blu, si fa chiamare la Colomba e viene da Cove. Nelle "
                "sue rime canta del suo Artegal, partito per il Santuario della Compassione e mai tornato.",
     'passi': [
         P('lazeena', "Hai conosciuto Lazeena, la cantastorie che si fa chiamare la Colomba.", CONOSCIUTA_LAZEENA,
           'giocatore'),
         P('artegal', "A Cove, sentito il nome di Lazeena, il ferito senza nome ha ritrovato per un attimo la memoria: è "
           "Artegal, e chiede che la sua Colomba sappia che è vivo.", flag(123, 1), 'mondo', nuovi=[(123, 0), (123, 1)]),
         P('sollievo', "Hai portato a Lazeena la notizia che Artegal è vivo, e lei ha cantato una strofa di sollievo.",
           flag(19, 1), 'mondo', nuovi=[(19, 1)],
           stato_nota="anche del giocatore: il karma, dato una volta sola (§2.3: da allora Lazeena sa che Artegal vive)"),
     ]},
    {'id': 'troppo_tardi', 'titolo': 'Troppo tardi?', 'ordine': 116, 'luogo': 'Terra dei Gargoyle',
     'sintesi': "Nella Terra dei Gargoyle un artigiano ha perso tutta la famiglia nei cataclismi e ha smesso di lavorare: "
                "per lui la salvezza è arrivata troppo tardi. Gli altri gargoyle perdono la pazienza, e l'armaiolo sa che "
                "cosa gli servirebbe.",
     'passi': [
         P('artigiano', "Hai parlato con l'artigiano gargoyle, che ha perso la famiglia e crede che la salvezza sia "
           "arrivata troppo tardi.", flag(172, 0), 'giocatore'),
         P('statue', "Hai ascoltato le statue dei tre principi, in fondo alle loro catacombe: Controllo, Passione e "
           "Diligenza.", {'tipo': 'tutte', 'di': [flag(189, 0), flag(190, 0), flag(191, 0)]}, 'giocatore'),
         P('al_lavoro', "Hai raccontato all'artigiano ciò che le tre statue ti hanno insegnato, e lui è tornato al "
           "lavoro.", flag(172, 1), 'mondo', nuovi=[(172, 1)]),
     ]},
    {'id': 'fiori_per_beyvin', 'titolo': 'I fiori per Beyvin', 'ordine': 117, 'luogo': 'Moonglow',
     'sintesi': "Manrel, il falegname di Moonglow, affida a chi va a trovare suo cugino Beyvin un mazzo di fiori da "
                "lasciare sulla tomba. Poi non gli resta che sperare che siano arrivati: Beyvin era l'uomo più onesto "
                "della città, e Moonglow è la città dell'Onestà.",
     'passi': [
         P('fiori', "Manrel ti ha affidato dei fiori da lasciare sulla tomba di suo cugino Beyvin.", flag(40, 7),
           'giocatore'),
         P('grazie', "Manrel ha visto la prova della tua visita alla tomba di Beyvin, e ti ha ringraziato per i fiori.",
           flag(40, 1), 'giocatore', nuovi=[(40, 1)]),
     ]},
    {'id': 'carta_di_nathaniel', 'titolo': 'La carta di Nathaniel', 'ordine': 118, 'luogo': 'Empath Abbey',
     'sintesi': "Sylaina Moorehead, vedova del pirata Nathaniel, vive in una casetta sulla spiaggia. Il marito le lasciò "
                "un medaglione d'oro con dentro un pezzo di carta nautica che, diceva, l'avrebbe fatta ricca; ma degli "
                "zingari glielo rubarono, e a lei resta solo il ricordo.",
     'passi': [
         P('sylaina', "Hai conosciuto Sylaina, la vedova del pirata Nathaniel.", flag(147, 0), 'giocatore'),
         P('tesoro', "Hai trovato il tesoro del Capitano Hawkins, dove portava anche la carta di Nathaniel.", TESORO,
           'giocatore'),
         P('verita', "Hai detto a Sylaina dove portava la carta di suo marito: al tesoro del Capitano Hawkins.",
           flag(147, 1), 'giocatore', nuovi=[(147, 1)]),
     ]},
    {'id': 'demone_del_deserto', 'titolo': 'Il demone del deserto', 'ordine': 119, 'luogo': "Serpent's Hold",
     'sintesi': "A Serpent's Hold il barone de Hugh vuole farsi un nome: con un esercito ucciderà il potente demone "
                "Sin'Vraal, signore delle creature che strisciano nel deserto. Koranada, maestro dell'Ordine, consiglia "
                "di andare a vedere che cosa il barone creda sia il coraggio.",
     'passi': [
         P('de_hugh', "Hai conosciuto il barone de Hugh, che a Serpent's Hold cerca guerrieri per il suo esercito.",
           flag(157, 0), 'giocatore'),
         P('sin_vraal', "Hai conosciuto Sin'Vraal: il «demone» del deserto è un gargoyle.", flag(141, 0), 'giocatore'),
         P('rinuncia', "Hai raccontato a de Hugh chi è davvero Sin'Vraal, e il barone ha rinunciato alla caccia.",
           flag(157, 1), 'mondo', nuovi=[(157, 1)]),
     ]},
    # il luogo si legge a ogni livello di spoiler, come la sintesi: non dice Moonglow, dove sta la sorella (il passo
    # nascosto; collaudo F6.4, 9/10/2026)
    {'id': 'due_sorelle', 'titolo': 'Le due sorelle', 'ordine': 120, 'luogo': 'Fra gli zingari',
     'sintesi': "Karina, la giovane figlia di Zoltan, re degli zingari, ama la vita sulla strada ma sente la mancanza "
                "della sorella, e chiede a chi incontra se ne ha notizie.",
     'passi': [
         P('karina', "Hai conosciuto Karina, la figlia di Zoltan, che sente la mancanza della sorella.",
           CONOSCIUTA_KARINA, 'giocatore'),
         P('penumbra', "Penumbra, la sorella di Karina, ti ha affidato un saluto per lei.", flag(41, 4), 'giocatore',
           nuovi=[(41, 4)]),
         P('saluto', "Hai portato a Karina il saluto di Penumbra.", flag(134, 1), 'giocatore', nuovi=[(134, 1)]),
     ]},
]

# I traguardi (D27 a, D28 a): «Fili ricuciti» per chi chiude tutte e sei, sui bit che le chiudono; «Un cuore grande»
# per l'obolo. Nessuno dei due e' segreto: le descrizioni non dicono soluzioni (si leggono a ogni livello di spoiler,
# f6/critica_fedelta.md:207).
FILI = [(19, 1), (172, 1), (40, 1), (147, 1), (157, 1), (134, 1)]
TRAGUARDI = [
    {'id': 'fili_ricuciti', 'titolo': 'Fili ricuciti',
     'descrizione': 'Chiudi tutte e sei le piccole storie che Britannia aveva lasciato a metà.', 'categoria': 'missioni',
     'segreto': False, 'condizione': {'tipo': 'tutte', 'di': [flag(n, b) for n, b in FILI]}},
    {'id': 'un_cuore_grande', 'titolo': 'Un cuore grande', 'descrizione': "Fai un'elemosina generosa a chi tende la mano.",
     'categoria': 'virtù', 'segreto': False, 'condizione': flag(47, 1)},
]


# Gli indizi: per ogni passo il posto (luogo di luoghi.json, casella, PNG e ore: le ore le calcola ore_sveglio()
# dall'agenda, salvo dove l'indizio dice di piu') e i tre livelli: il vago (senza nomi di persona), il chiaro, l'esplicito
# (con le parole da scrivere, che devono rispondere davvero: 'parole', come [(PNG, bit del blocco, [parole italiane])],
# controllate sulle righe KEYWORDS che portano a quel SETF; o (listato, chiave inglese, [parole]) per una riga data).
# {ORE} nel testo e' l'orario del personaggio, {SETTIMANA} il testo degli zingari. Il terzo livello dice il karma come
# lo dà il listato ({KARMA}: «Il karma sale di N, la prima volta.»). Il PNG del posto il Diario lo nomina (dal chiaro in
# su, «Da Lazeena»): lo si mette solo se il chiaro dice gia' chi e'; se no 'png_fonte' lo cita soltanto nelle fonti.
def D(luogo, x, y, z, png, ore='auto'):
    return {'luogo': luogo, 'x': x, 'y': y, 'z': z, 'png': png, 'ore': ore}


INDIZI = {
    'colomba_di_cove/lazeena': {
        'dove': D('Britain', 382, 402, 0, 19),
        'indizi': [
            "Alla Taverna del Cinghiale Blu una cantastorie in rima aspetta qualcuno che non torna.",
            "Lazeena, la cantastorie della Taverna del Cinghiale Blu di Britain, canta in rima: chiedetele il nome e "
            "fatevi cantare le sue rime.",
            "Alla Taverna del Cinghiale Blu, nella parte orientale di Britain (verso 382,402; {ORE}, poi dorme), chiedete a "
            "Lazeena «nome», poi «rima»: canta del suo Artegal, partito per il Santuario della Compassione e mai tornato."],
        'parole': [('A019_Lazeena', 'name', ['nome']), ('A019_Lazeena', 'rhym', ['rima'])],
        'fonti': ['setf', 'personaggi'],
    },
    'colomba_di_cove/artegal': {
        # il posto senza il PNG: diario.js scrive il nome del PNG del posto («Da Artegal»), e fino a questo passo per
        # chi gioca e' il ferito senza nome («persona che dorme»; collaudo F6.4, 9/10/2026). La casella resta (la Mappa
        # e «Adesso»); il letto si cita lo stesso nelle fonti (png_fonte)
        'dove': D('Cove', 570, 364, 0, None, ore=None),
        'png_fonte': 123,
        'indizi': [
            "Chi partì per il santuario forse non è andato lontano: fra i feriti di una spedizione c'è chi non sa più dire "
            "il proprio nome.",
            "A Cove, nella casa dove l'infermiera Sasha cura i superstiti della spedizione al Santuario della Compassione, "
            "un uomo coperto di cicatrici non dice il suo nome: parlategli di Lazeena.",
            "Nella casa di cura sul lato est di Cove (570,364) parlate con l'uomo coperto di cicatrici, che sullo schermo "
            "è «persona che dorme», e dite «Lazeena» (o «Colomba»): per un istante ritrova la memoria. Si chiama Artegal, e "
            "vi chiede di dire alla sua Colomba che è vivo.{SASHA}"],
        'parole': [(123, 1, ['Lazeena', 'Colomba'])],
        'fonti': ['setf', 'personaggi'],
    },
    'colomba_di_cove/sollievo': {
        'dove': D('Britain', 382, 402, 0, 19),
        'indizi': [
            "Chi aspetta da settimane merita una buona notizia.",
            "Tornate da Lazeena alla Taverna del Cinghiale Blu e parlatele di Artegal.",
            "Dopo aver parlato con Artegal, a Cove, chiedete a Lazeena «Artegal» alla Taverna del Cinghiale Blu ({ORE}): "
            "le dite che è vivo, e lei canta una strofa di sollievo. {KARMA}"],
        'parole': [(19, 1, ['Artegal'])],
        'fonti': ['setf', 'personaggi'],
    },
    'troppo_tardi/artigiano': {
        'dove': D(None, 112, 132, 5, 172),
        'indizi': [
            "Fra i gargoyle c'è chi ha perso tutto e non lavora più: per parlargli dovrete capire la sua lingua e portare "
            "il segno della resa.",
            "Con la lingua dei gargoyle e l'Amuleto della Sottomissione addosso, parlate con l'artigiano gargoyle che si "
            "aggira a nord delle stanze di Draxinusom.",
            "Studiato il vocabolario gargoyle e con l'Amuleto della Sottomissione addosso all'Avatar, andate "
            "dall'artigiano (verso 112,132 nella Terra dei Gargoyle, a nord delle stanze di Draxinusom; sveglio {ORE}) e "
            "parlategli: vi dice che la salvezza è arrivata troppo tardi. Chiedetegli del suo «dolore» e dell'«aiuto» che "
            "non crede gli darete."],
        'parole': [('B073_Goodscrafter', 'grie', ['dolore']), ('B073_Goodscrafter', 'help', ['aiuto'])],
        'fonti': ['setf', 'personaggi', ('B073_Goodscrafter', ['IF 21 VAR d3:1 EQ d3:76 d3:0 OBJINPARTY d3:1 EQ LAND EVAL'],
                                          'parla solo con la lingua e l\'amuleto addosso all\'Avatar')],
    },
    'troppo_tardi/statue': {
        'dove': D(None, None, None, None, None, ore=None),
        'indizi': [
            "Il dolore dell'artigiano ha una cura, dicono i suoi: i principi che i gargoyle onorano nelle catacombe.",
            "Ascoltate le statue di Mondain, Minax ed Exodus, in fondo alle catacombe del Controllo, della Passione e della "
            "Diligenza: secondo l'armaiolo gargoyle, è lì che l'artigiano dovrebbe andare.",
            "Le tre statue stanno in fondo alle catacombe sotto i santuari del Controllo (a ovest), della Passione (a est) e "
            "della Diligenza (a sud) della Terra dei Gargoyle: la strada è negli indizi della sacra missione. Basta "
            "parlare con ciascuna, anche solo per congedarsi. L'armaiolo gargoyle ve ne parla se gli chiedete "
            "dell'«artigiano» e poi del «disonore»."],
        'parole': [('B075_Weaponsmith', 'good', ['artigiano']), ('B075_Weaponsmith', 'dish', ['disonore'])],
        'fonti': ['setf', ('B075_Weaponsmith', ['KEYWORDS "good"', 'KEYWORDS "dish"', 'needs a trip to the @catacombs',
                                                'KEYWORDS "cata"', 'sent there by the Temple of @Singularity'],
                           'l\'armaiolo manda l\'artigiano alle catacombe dei tre principi')],
    },
    'troppo_tardi/al_lavoro': {
        'dove': D(None, 112, 132, 5, 172),
        'indizi': [
            "Ciò che le statue hanno insegnato a voi può servire anche a chi ha perso tutto.",
            "Tornate dall'artigiano gargoyle e raccontategli che cosa vi hanno insegnato le tre statue.",
            "Dopo aver ascoltato le tre statue, parlate con l'artigiano (lingua gargoyle, Amuleto della Sottomissione "
            "addosso all'Avatar; {ORE}) e dite «controllo», «passione» o «diligenza»: gli raccontate la lezione dei tre "
            "principi, e torna al lavoro. {KARMA}"],
        'parole': [(172, 1, ['controllo', 'passione', 'diligenza'])],
        'fonti': ['setf', 'personaggi'],
    },
    'fiori_per_beyvin/fiori': {
        'dove': D('Moonglow', 931, 540, 0, 40),
        'indizi': [
            "Un falegname di Moonglow vorrebbe che qualcuno portasse dei fiori sulla tomba di suo cugino.",
            "Manrel, il falegname di Moonglow, chiede a chi va a trovare il cugino Beyvin di lasciare dei fiori sulla sua "
            "tomba: chiedetegli di Beyvin.",
            "Parlate con Manrel, nella parte sud-orientale di Moonglow (nella sua bottega dalle 9 alle 11 e dalle 16 alle "
            "21, alla Taverna della Bottiglia Blu dalle 11 alle 16, verso 929,530): chiedetegli di Beyvin (o della "
            "cripta, della chiave) e rispondete sì a entrambe le domande. Vi dà la chiave della cripta di Beyvin e un mazzo "
            "di fiori da lasciare sulla tomba; se portate troppo peso, tornate più tardi."],
        'parole': [('A040_Manrel', 'beyv', ['Beyvin', 'cripta', 'chiave'])],
        'fonti': ['setf', 'personaggi'],
    },
    'fiori_per_beyvin/grazie': {
        'dove': D('Moonglow', 931, 540, 0, 40),
        'indizi': [
            "Il cugino vorrà sapere se i fiori sono arrivati: la vostra parola non gli basterà.",
            "Lasciate i fiori sulla tomba di Beyvin e tornate da Manrel: per ringraziarvi vorrà una prova che nella tomba "
            "ci siete stati davvero.",
            "Posate il mazzo di fiori sulla tomba di Beyvin, nella sua cripta sotto Moonglow, e prendete la Runa "
            "dell'Onestà, che è fra le sue ossa. Poi, senza mazzi di fiori nella compagnia, tornate da Manrel ({ORE}) con "
            "la runa (può portarla chiunque della compagnia): chiedetegli dei «fiori» (o di «Beyvin») e rispondete sì. La "
            "runa gli basta come prova, e vi ringrazia. {KARMA} Senza la runa dice soltanto che lo spera; con dei fiori "
            "nella compagnia vi chiede di lasciarli sulla tomba."],
        'parole': [(40, 1, ['fiori', 'Beyvin'])],
        'fonti': ['setf', 'personaggi', 'oggetti_2'],
    },
    'carta_di_nathaniel/sylaina': {
        'dove': D('Empath Abbey', 84, 179, 0, 147, ore='dalle 11 a mezzanotte'),
        'indizi': [
            "Una vedova che vive di quel che offre il mare ha perduto il ricordo più caro del marito.",
            "Sylaina Moorehead, vedova del pirata Nathaniel, vive in una casetta sulla spiaggia a nord-ovest di Empath "
            "Abbey: chiedetele del medaglione.",
            "Andate da Sylaina (verso 84,179, a nord-ovest di Empath Abbey, dalle 11 a mezzanotte: dopo è con il trovatore "
            "Sionnach, e con lui accanto non vi dà retta) e chiedetele «medaglione» o «mappa»: degli zingari le rubarono un "
            "medaglione d'oro con dentro un pezzo di carta nautica."],
        'parole': [('B048_Sylaina', 'lock', ['medaglione']), ('B048_Sylaina', 'pira', ['mappa'])],
        'fonti': ['setf', 'personaggi', 'sionnach'],
    },
    'carta_di_nathaniel/tesoro': {
        'dove': D('Pirate Cave', 155, 213, 4, None, ore=None),
        'indizi': [
            "La carta del medaglione portava davvero a un tesoro.",
            "Il pezzo di carta rubato a Sylaina è uno dei nove pezzi della mappa del Capitano Hawkins: ricomponete la mappa "
            "e trovate il tesoro.",
            "Il pezzo di Sylaina è quello che vende Arturos, lo zingaro fra Paws e Trinsic. Il tesoro di Hawkins è al quarto "
            "livello della grotta dei pirati, dietro una porta d'acciaio da far saltare: gli indizi della missione «La "
            "mappa strappata» dicono come. {TESORO}"],
        'parole': [],
        'fonti': ['tesoro'],
    },
    'carta_di_nathaniel/verita': {
        'dove': D('Empath Abbey', 84, 179, 0, 147, ore='dalle 11 a mezzanotte'),
        'indizi': [
            "La vedova merita di sapere che il marito, almeno una volta, le aveva detto la verità.",
            "Tornate da Sylaina con la tavola d'argento del tesoro e parlatele del tesoro.",
            "{TESORO_CON} chiedete a Sylaina «tesoro» (o «mappa», «pirata»; dalle 11 a mezzanotte): le raccontate dove "
            "portava la carta di Nathaniel. {KARMA} Poi vi chiede se volete darle una parte dell'oro: è un dono libero, "
            "lo paga l'Avatar e non cambia il karma."],
        'parole': [(147, 1, ['tesoro', 'mappa', 'pirata'])],
        'fonti': ['setf', 'personaggi'],
    },
    'demone_del_deserto/de_hugh': {
        'dove': D("Serpent's Hold", 547, 934, 0, 157),
        'indizi': [
            "A Serpent's Hold un guerriero in armatura nera cerca uomini coraggiosi per un'impresa che dovrebbe dargli la "
            "fama.",
            "Parlate con il barone de Hugh a Serpent's Hold e chiedetegli del suo esercito.",
            "A Serpent's Hold parlate con de Hugh ({ORE}: fino alle 13 verso 589,931, dalle 13 alle 15 verso 547,934, poi "
            "verso 556,938) e chiedetegli dell'«esercito»: con i suoi uomini vuole uccidere il potente demone Sin'Vraal, "
            "nel deserto all'estremità nord-orientale di Britannia."],
        'parole': [('B058_de_Hugh', 'army', ['esercito'])],
        'fonti': ['setf', 'personaggi'],
    },
    'demone_del_deserto/sin_vraal': {
        'dove': D(None, 811, 241, 0, 141),
        'indizi': [
            "Prima di marciare contro un demone, conviene sapere chi sia davvero.",
            "Sin'Vraal vive in una capanna nella regione arida a sud del Santuario del Sacrificio: andate a trovarlo e "
            "chiedetegli il nome.",
            "Andate alla capanna di Sin'Vraal, una settantina di passi a sud del Santuario del Sacrificio (811,241; {ORE}, "
            "poi dorme), e chiedetegli «nome»: è un gargoyle che non sa volare, fuggito dal suo popolo. Solo dopo che vi "
            "ha detto il suo nome potrete raccontarlo a de Hugh."],
        'parole': [('B042_Sin_Vraal', 'name', ['nome'])],
        'fonti': ['setf', 'personaggi', 'luoghi'],
    },
    'demone_del_deserto/rinuncia': {
        'dove': D("Serpent's Hold", 547, 934, 0, 157),
        'indizi': [
            "Il barone merita di sapere contro chi vuole marciare.",
            "Tornate da de Hugh e parlategli di Sin'Vraal.",
            "Dopo aver chiesto il nome a Sin'Vraal, dite a de Hugh «demone» (o «Sin'Vraal», «uccidere»; {ORE}): gli "
            "raccontate chi è davvero il gargoyle del deserto, e il barone rinuncia alla caccia. {KARMA}{KORANADA}"],
        'parole': [(157, 1, ['demone', "Sin'Vraal", 'uccidere'])],
        'fonti': ['setf', 'personaggi'],
    },
    'due_sorelle/karina': {
        'dove': D(None, None, None, None, 134, ore=None),
        'indizi': [
            "Fra gli zingari della Via del Re una ragazza sente la mancanza della sorella.",
            "Karina, la figlia di Zoltan, viaggia con gli zingari fra Yew, Trinsic e Britain: chiedetele della sorella.",
            "{SETTIMANA} Chiedete a Karina «nome», poi «sorella»: si chiama Penumbra, e Karina vi chiede se ne avete "
            "notizie. {BUGIA}"],
        'parole': [('B035_Karina', 'name', ['nome']), ('B035_Karina', 'sist', ['sorella'])],
        'fonti': ['setf', 'personaggi', 'giorno'],
    },
    'due_sorelle/penumbra': {
        'dove': D('Moonglow', 922, 502, 0, 41),
        'indizi': [
            "La sorella lontana vede lontano: andate a trovarla.",
            "La sorella di Karina è Penumbra, l'indovina di Moonglow: parlatele di Karina.",
            "A Moonglow parlate con Penumbra (verso 922,502; {ORE}) e dite «Karina» (o «sorella»): vi affida un saluto "
            "per lei."],
        'parole': [(41, 4, ['Karina', 'sorella'])],
        'fonti': ['setf', 'personaggi'],
    },
    'due_sorelle/saluto': {
        'dove': D(None, None, None, None, 134, ore=None),
        'indizi': [
            "Ora sì che avete notizie della sorella.",
            "Tornate da Karina e portatele il saluto di Penumbra.",
            "{SETTIMANA} Chiedete a Karina «sorella» (o «Penumbra») e rispondete sì: riceve il saluto della sorella. "
            "{KARMA}"],
        'parole': [(134, 1, ['sorella', 'Penumbra'])],
        'fonti': ['setf', 'personaggi', 'giorno'],
    },
}

# Le ricette degli indizi espliciti, per il banco (gruppo F6.4: tools/u6interp.py sul listato con le parole chiave
# italiane del .po): il mondo, le parole italiane che l'indizio fa scrivere, il bit che deve accendersi e il karma.
# 'senza': ricette in cui il bit NON deve accendersi (cio' che l'indizio dice che non basta).
RICETTE = [
    {'passo': 'colomba_di_cove/artegal', 'listato': 'B024_Artegal', 'risposte': ['Lazeena'], 'bit': [(123, 0), (123, 1)]},
    {'passo': 'colomba_di_cove/sollievo', 'listato': 'A019_Lazeena', 'mondo': {'bit': [(123, 1)]},
     'risposte': ['Artegal'], 'bit': [(19, 1)], 'karma': 5},
    {'passo': 'colomba_di_cove/sollievo', 'listato': 'A019_Lazeena', 'risposte': ['Artegal'], 'senza': True,
     'nota': 'senza aver parlato con Artegal'},
    {'passo': 'troppo_tardi/al_lavoro', 'listato': 'B073_Goodscrafter',
     'mondo': {'gargoyle': True, 'oggetti': '1:76', 'bit': [(189, 0), (190, 0), (191, 0)]},
     'risposte': ['controllo'], 'bit': [(172, 1)], 'karma': 5},
    {'passo': 'troppo_tardi/al_lavoro', 'listato': 'B073_Goodscrafter', 'mondo': {'gargoyle': True, 'oggetti': '1:76'},
     'risposte': ['controllo'], 'senza': True, 'nota': 'senza le tre statue'},
    {'passo': 'fiori_per_beyvin/grazie', 'listato': 'A040_Manrel', 'mondo': {'bit': [(40, 7)], 'oggetti': '2:242'},
     'risposte': ['fiori', 's'], 'bit': [(40, 1)], 'karma': 2},
    {'passo': 'fiori_per_beyvin/grazie', 'listato': 'A040_Manrel', 'mondo': {'bit': [(40, 7)]},
     'risposte': ['fiori', 's'], 'senza': True, 'nota': 'senza la runa'},
    {'passo': 'fiori_per_beyvin/grazie', 'listato': 'A040_Manrel', 'mondo': {'bit': [(40, 7)], 'oggetti': '2:242,1:139'},
     'risposte': ['fiori', 's'], 'senza': True, 'nota': 'con dei fiori nella compagnia (niente karma tolto)',
     'karma': 0},
    {'passo': 'carta_di_nathaniel/verita', 'listato': 'B048_Sylaina', 'mondo': {'oggetti': '2:389'},
     'risposte': ['tesoro', 'n'], 'bit': [(147, 1)], 'karma': 5},
    {'passo': 'carta_di_nathaniel/verita', 'listato': 'B048_Sylaina', 'risposte': ['tesoro', 'n'], 'senza': True,
     'nota': 'senza il tesoro'},
    {'passo': 'demone_del_deserto/rinuncia', 'listato': 'B058_de_Hugh', 'mondo': {'bit': [(157, 0), (141, 0)]},
     'risposte': ['demone'], 'bit': [(157, 1)], 'karma': 2},
    {'passo': 'demone_del_deserto/rinuncia', 'listato': 'B058_de_Hugh', 'mondo': {'bit': [(157, 0)]},
     'risposte': ['demone'], 'senza': True, 'nota': "senza aver chiesto il nome a Sin'Vraal"},
    {'passo': 'due_sorelle/penumbra', 'listato': 'A041_Penumbra', 'mondo': {'bit': [(41, 0)]}, 'risposte': ['Karina'],
     'bit': [(41, 4)]},
    {'passo': 'due_sorelle/saluto', 'listato': 'B035_Karina', 'mondo': {'bit': [(41, 0), (41, 4)]},
     'risposte': ['sorella', 's'], 'bit': [(134, 1)], 'karma': 2},
    {'passo': 'due_sorelle/saluto', 'listato': 'B035_Karina', 'mondo': {'bit': [(41, 0)]}, 'risposte': ['sorella', 's'],
     'senza': True, 'nota': 'Penumbra incontrata ma senza il saluto (niente karma)', 'karma': 0},
    {'passo': 'due_sorelle/saluto', 'listato': 'B035_Karina', 'risposte': ['sorella', 's'], 'senza': True,
     'nota': 'senza aver mai incontrato Penumbra: la bugia costa 2', 'karma': -2},
    {'passo': 'un_cuore_grande', 'listato': 'A047_Heftimus', 'mondo': {'oro': '1:50'}, 'risposte': ['s', '10'],
     'bit': [(47, 1)], 'karma': 2},
    {'passo': 'un_cuore_grande', 'listato': 'A047_Heftimus', 'mondo': {'oro': '1:50'}, 'risposte': ['s', '9'],
     'senza': True, 'nota': 'meno di 10 monete', 'karma': 0},
    {'passo': 'un_cuore_grande', 'listato': 'A047_Heftimus', 'mondo': {'oro': '1:50', 'bit': [(47, 1)]},
     'risposte': ['s', '10'], 'senza': True, 'nota': 'la seconda volta niente karma', 'karma': 0},
]


# ----- costruzione --------------------------------------------------------------------------------------------------
def righe_testo(nums):
    """[3, 4, 5, 9] -> '3-5, 9'."""
    nums = sorted(set(nums))
    out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append(str(nums[i]) if i == j else '%d-%d' % (nums[i], nums[j]))
        i = j + 1
    return ', '.join(out)


def setf_della_build(L, npc, bit):
    """I SETF di (npc, bit) nella build: [(listato, riga)], con i listati di mod/converse che prevalgono."""
    return L.setf(npc, bit)


def foglie(c):
    if c.get('tipo') in ('tutte', 'una'):
        return [x for y in c['di'] for x in foglie(y)]
    if c.get('tipo') == 'non':
        return foglie(c['di'])
    return [c]


def fonte_flag(L, npc, bit):
    """«mod/converse/B024_Artegal.u6s:12, 20 (SETF 1; ADDKARMA 5)» per i SETF del bit nella build."""
    dove = setf_della_build(L, npc, bit)
    per = {}
    for l, i in dove:
        per.setdefault(l, []).append(i)
    parti = []
    for l, ii in per.items():
        k = [l.karma(i) for i in ii]
        k = [x for x in k if x]
        extra = ''
        if k:
            extra = '; %sKARMA %d a %d' % ('ADD' if k[0][0] > 0 else 'SUB', abs(k[0][0]), k[0][1])
        parti.append('%s:%s (SETF %d%s%s)' % (l.rel, righe_testo(ii), bit, '' if l.npc == npc else ' di %d' % npc, extra))
    return '; '.join(parti)


def controlla_parole(L, po, chiave, parole, nuovo):
    """Le parole italiane che un indizio fa scrivere rispondono alle righe KEYWORDS giuste: [(listato, riga KEYWORDS, riga
    del .po, parole)]. parole: [(PNG, bit, [parole])] per le righe che portano al SETF di quel bit, o (listato, chiave
    inglese, [parole]) per una riga data. Si ferma se una parola non risponde."""
    fuori = []
    for p in parole:
        if isinstance(p[0], int):
            npc, bit, dette = p
            dove = [(l, i) for l, i in setf_della_build(L, npc, bit) if l.mod or not nuovo]
            if not dove:
                return None
            righe = []
            for l, i in dove:
                for k in l.chiavi_che_portano(i):
                    righe.append((l, k))
            if not righe:
                sys.exit('%s: nessuna riga KEYWORDS porta al SETF %d/%d (%s)' % (chiave, npc, bit, fonte_flag(L, npc, bit)))
        else:
            nome, inglese, dette = p
            l = L.per_nome.get(nome)
            if l is None:
                sys.exit('%s: manca il listato %s' % (chiave, nome))
            righe = [(l, i) for i in range(1, l.n() + 1) if l.parole(i) is not None and inglese in l.parole(i).split(',')]
            if not righe:
                sys.exit('%s: %s non ha una riga KEYWORDS con «%s»' % (chiave, l.rel, inglese))
            righe = righe[:1]
        for w in dette:
            buone = []
            for l, i in righe:
                it, n = po.chiavi(l.nome, l.parole(i))
                if it is None:
                    avvisi.append('%s: %s:%d, le parole «%s» non sono ancora nel .po' % (chiave, l.rel, i, l.parole(i)))
                    return None
                if risponde(it, w):
                    buone.append((l, i, n, it))
            if not buone:
                sys.exit('%s: «%s» non risponde a nessuna delle righe KEYWORDS che portano li\': %s' % (
                    chiave, w, '; '.join('%s:%d «%s» -> «%s»' % (l.rel, i, l.parole(i), po.chiavi(l.nome, l.parole(i))[0])
                                         for l, i in righe)))
            fuori.append((buone[0][0], buone[0][1], buone[0][2], w))
    return fuori


def testo_karma(L, npc, bit):
    k = [l.karma(i) for l, i in setf_della_build(L, npc, bit)]
    k = [x for x in k if x]
    if not k:
        return ''
    n = k[0][0]
    return 'Il karma %s di %d, la prima volta.' % ('sale' if n > 0 else 'scende', abs(n))


def righe_tesoro(L):
    """Le righe degli IF del listato di Sylaina che guardano il tesoro (la tavola 389, il mantello 81, il bit 4 di
    Homer): (listato, [righe]) o (None, [])."""
    dove = [(l, i) for l, i in L.setf(147, 1) if l.mod]
    if not dove:
        return None, []
    l = dove[0][0]
    return l, [i for i in range(1, l.n() + 1) if l.codice(i).startswith('IF ') and
               re.search(r'\bd[34]:(389|81) d3:0 OBJINPARTY|d3:116 d3:4 FLAG', l.codice(i))]


def condizione_tesoro(L):
    """La condizione del tesoro come la legge il listato di Sylaina negli IF che portano alla verita': si riconoscono la
    tavola 389 e il mantello 81 (OBJINPARTY) e il bit 4 di Homer (116). Torna la condizione del sito e le tre prove
    (tavola, Homer, mantello) per il testo degli indizi."""
    l, righe = righe_tesoro(L)
    if l is None:
        return TESORO, None
    testo = '\n'.join(l.codice(i) for i in righe)
    c389 = re.search(r'\bd[34]:389 d3:0 OBJINPARTY', testo) is not None
    c81 = re.search(r'\bd[34]:81 d3:0 OBJINPARTY', testo) is not None
    c116 = re.search(r'd3:116 d3:4 FLAG', testo) is not None
    di = []
    if c389:
        di.append({'tipo': 'oggetto', 'obj': 389})
    if c116:
        di.append(flag(116, 4))
    if c81:
        di.append({'tipo': 'oggetto', 'obj': 81})
    if not di:
        avvisi.append('%s: il listato di Sylaina non guarda ne\' la tavola 389, ne\' il mantello 81, ne\' il bit 4 di Homer: '
                      'il passo tesoro resta come nel disegno' % l.rel)
        return TESORO, (True, True, False)
    if di != TESORO['di']:
        avvisi.append('carta_di_nathaniel/tesoro: il listato guarda %s, il disegno del sito %s' % (
            json.dumps(di), json.dumps(TESORO['di'])))
    return (di[0] if len(di) == 1 else {'tipo': 'una', 'di': di}), (c389, c116, c81)


def frase_tesoro(prove):
    c389, c116, c81 = prove or (True, True, True)
    cose = []
    if c389:
        cose.append("la tavola d'argento del tesoro")
    if c81:
        cose.append('il mantello di tempesta')
    testo = 'Per Sylaina conta avere nella compagnia ' + ' o '.join(cose) if cose else ''
    if c116:
        testo += (', o aver già riportato il mantello a Homer' if cose else 'Per Sylaina conta aver riportato il '
                  'mantello di tempesta a Homer')
    con = ('Con ' + ' o '.join(cose) + ' nella compagnia' if cose else 'Dopo aver riportato il mantello a Homer') + \
        (' (o dopo aver riportato il mantello a Homer),' if cose and c116 else ',')
    return testo + '.', con


def costruisci(L, po, personaggi, luoghi, mostra_parole=False):
    """Le missioni, i traguardi e gli indizi che i listati di oggi permettono; e cio' che resta fuori."""
    png = {p['id']: p for p in personaggi}
    fuori_missioni, fuori_indizi, saltate = [], {}, []
    tesoro, prove = condizione_tesoro(L)
    for m in MISSIONI:
        mancano = []
        passi = []
        for p in m['passi']:
            cond = tesoro if p['id'] == 'tesoro' and m['id'] == 'carta_di_nathaniel' else p['condizione']
            for n, b in p['nuovi']:
                if not any(l.mod for l, _ in L.setf(n, b)):
                    mancano.append('%d/%d' % (n, b))
            for f in foglie(cond):
                if f['tipo'] == 'flag' and not L.setf(f['npc'], f['bit']):
                    mancano.append('%d/%d' % (f['npc'], f['bit']))
            passi.append((p, cond))
        if mancano:
            saltate.append((m['id'], sorted(set(mancano))))
            continue
        voce = {'id': m['id'], 'titolo': m['titolo'], 'tipo': 'secondaria', 'ordine': m['ordine'], 'luogo': m['luogo'],
                'sintesi': m['sintesi'], 'passi': []}
        for p, cond in passi:
            fonti = [fonte_flag(L, f['npc'], f['bit']) for f in foglie(cond) if f['tipo'] == 'flag']
            if p['id'] == 'tesoro':
                l, rr = righe_tesoro(L)
                fonti = ['mappa/web/dati/oggetti_4.json (tavola d\'argento 389 a 155,213,4)',
                         '%s:%s (le prove del tesoro che legge Sylaina)' % (l.rel, righe_testo(rr))] + fonti
            x = {'id': p['id'], 'testo': p['testo'], 'condizione': cond, 'stato_di': p['stato_di']}
            if p['stato_nota']:
                x['stato_nota'] = p['stato_nota']
            x['fonte'] = '; '.join(fonti)
            voce['passi'].append(x)
        fuori_missioni.append(voce)
        for p, _ in passi:
            k = '%s/%s' % (m['id'], p['id'])
            fuori_indizi[k] = indizio(L, po, png, luoghi, k, m, p, prove)
    entrate = {m['id'] for m in fuori_missioni}
    traguardi, saltati = [], []
    for t in TRAGUARDI:
        ff = foglie(t['condizione'])
        if t['id'] == 'fili_ricuciti' and len(entrate) < len(MISSIONI):
            saltati.append((t['id'], 'entra con tutte e sei le missioni (oggi %d)' % len(entrate)))
            continue
        if not all(any(l.mod for l, _ in L.setf(f['npc'], f['bit'])) for f in ff):
            saltati.append((t['id'], 'manca il SETF in mod/converse'))
            continue
        x = {k: t[k] for k in ('id', 'titolo', 'descrizione', 'categoria', 'segreto', 'condizione')}
        x['fonte'] = '; '.join(fonte_flag(L, f['npc'], f['bit']) for f in ff)
        if t['id'] == 'un_cuore_grande':
            x['fonte'] += '; src/converse/A047_Heftimus.u6s:3-28 (l\'obolo dell\'originale, senza karma); D28 a'
        else:
            x['fonte'] += '; D27 a: le sei missioni della F6.4'
        traguardi.append(x)
    return fuori_missioni, traguardi, fuori_indizi, saltate, saltati


def indizio(L, po, png, luoghi, chiave, m, p, prove):
    v = INDIZI[chiave]
    d = dict(v['dove'])
    persona = png.get(d['png']) if d['png'] is not None else None
    if d['ore'] == 'auto':
        d['ore'] = ore_sveglio(persona) if persona else None
    nuovo = bool(p['nuovi'])
    parole = controlla_parole(L, po, chiave, v['parole'], nuovo) if v['parole'] else []
    if parole is None:
        avvisi.append('%s: parole non controllabili (listato o .po non ancora pronti)' % chiave)
        parole = []
    testi = []
    for t in v['indizi']:
        if '{ORE}' in t:
            if not d['ore']:
                sys.exit('%s: {ORE} senza orario' % chiave)
            t = t.replace('{ORE}', d['ore'])
        if '{KARMA}' in t:
            f = foglie(p['condizione'])[0]
            t = t.replace('{KARMA}', testo_karma(L, f['npc'], f['bit'])).replace('  ', ' ').strip()
        if '{SETTIMANA}' in t:
            t = t.replace('{SETTIMANA}', testo_settimana(persona, luoghi))
        if '{BUGIA}' in t:
            t = t.replace('{BUGIA}', karina_bugia(L))
        if '{SASHA}' in t:
            t = t.replace('{SASHA}', frase_sasha(L, po))
        if '{KORANADA}' in t:
            t = t.replace('{KORANADA}', frase_koranada(L, po))
        if '{TESORO}' in t or '{TESORO_CON}' in t:
            frase, con = frase_tesoro(prove)
            t = t.replace('{TESORO}', frase).replace('{TESORO_CON}', con)
        testi.append(' '.join(t.split()))
    # le fonti
    fonti = []
    f0 = [f for f in foglie(p['condizione']) if f['tipo'] == 'flag']
    if 'setf' in v['fonti']:
        fonti += [fonte_flag(L, f['npc'], f['bit']) for f in f0]
    per_listato = {}
    for l, i, n, w in parole:
        per_listato.setdefault(l.rel, set()).add(i)
    fonti += ['%s:%s (parole)' % (rel, righe_testo(ii)) for rel, ii in per_listato.items()]
    po_righe = sorted({n for _, _, n, _ in parole if n})
    if parole and po_righe:
        fonti.append('%s:%s (%s)' % (po.rel, ', '.join(str(x) for x in po_righe),
                                      ', '.join('«%s»' % w for _, _, _, w in parole)))
    for x in v['fonti']:
        if isinstance(x, tuple):
            # (listato, [testi da cercare nel codice], perche'): le righe dove stanno, nel listato della build
            nome, cerca, perche = x
            l = L[nome]
            nums = []
            for t in cerca:
                trovate = [i for i in range(1, l.n() + 1) if t in l.codice(i)]
                if not trovate:
                    sys.exit('%s: in %s manca «%s»' % (chiave, l.rel, t))
                nums.append(trovate[0])
            fonti.append('%s:%s (%s)' % (l.rel, righe_testo(nums), perche))
        elif x == 'personaggi' and (persona or v.get('png_fonte') is not None):
            # png_fonte: il PNG da cui vengono casella e ore quando il posto non lo nomina (il ferito di Cove)
            chi = persona or png[v['png_fonte']]
            if chi.get('agenda'):
                fonti.append('mappa/web/dati/personaggi.json (agenda di %s)' % (chi.get('nome') or chi['id']))
            else:
                fonti.append('mappa/web/dati/personaggi.json (%s a %d,%d, senza agenda)' % (
                    chi.get('nome') or chi['id'], chi['x'], chi['y']))
        elif x == 'giorno':
            fonti.append('mappa/web/assets/comune.js:%s (U6.Agenda: la regola dell'originale col giorno della settimana, '
                         'ScummVM che non lo guarda finché la F6.7 non lo fa seguire, chi viene da lontano che può non '
                         'arrivare)' % righe_comune())
        elif x == 'sionnach':
            fonti.append('src/converse/B048_Sylaina.u6s:7-10 (con Sionnach accanto, NPCNEARBY 179); '
                         'mappa/web/dati/personaggi.json (agenda di Sionnach, PNG 179)')
        elif x == 'tesoro':
            l, rr = righe_tesoro(L)
            fonti.append('mappa/web/dati/oggetti_4.json (tavola d\'argento 389 a 155,213,4); src/converse/B039_Arturos.u6s:'
                         '206-266 (il pezzo 402); src/converse/B048_Sylaina.u6s:67-84 (il medaglione e la carta); '
                         'mappa/web/dati/indizi.json (mappa_strappata/tesoro, mappa_strappata/mantello)')
            if l:
                fonti.append('%s:%s (le prove del tesoro che legge Sylaina)' % (l.rel, righe_testo(rr)))
        elif x == 'luoghi':
            fonti.append('mappa/web/dati/luoghi.json (Santuario del Sacrificio)')
        elif x == 'oggetti_2':
            fonti.append('mappa/web/dati/oggetti_2.json (la Runa dell\'Onestà 242 fra le ossa a 219,147,2)')
    return {'dove': d, 'indizi': testi, 'fonte': '; '.join(fonti)}


def karina_bugia(L):
    """La frase sulla bugia a Karina, se il listato la punisce (SUBKARMA nel blocco che lo dice): «Se dite di sì senza
    averla mai incontrata, Karina se ne accorge, e il karma scende di 2.»"""
    l = L.per_nome.get('B035_Karina')
    if l is None or not l.mod:
        return ''
    for i in range(1, l.n() + 1):
        m = re.match(r'^SUBKARMA (?:d3:)?(\d+) EVAL$', l.codice(i))
        if m and int(m.group(1)) != 5:            # il -5 dell'originale e' il «no» alla danza (B035:123)
            return ('Se dite di sì senza averla mai incontrata, Karina se ne accorge, e il karma scende di %d ogni volta.'
                    % int(m.group(1)))
    return ''


def frase_sasha(L, po):
    """Sasha indica il letto, se il listato di Sasha lo fa (facoltativo, §3.4): la parola che lo fa dire."""
    l = L.per_nome.get('B027_Sasha')
    if l is None or not l.mod:
        return ''
    for i in range(1, l.n() + 1):
        k = l.parole(i)
        if k and ('laze' in k.split(',') or 'arte' in k.split(',') or 'arta' in k.split(',')):
            it, _ = po.chiavi(l.nome, k)
            if it and risponde(it, 'Lazeena'):
                return ' Se non trovate il letto, chiedete «Lazeena» all\'infermiera Sasha.'
            if it and risponde(it, 'Artegal'):
                return ' Se non trovate il letto, chiedete «Artegal» all\'infermiera Sasha.'
    return ''


def frase_koranada(L, po):
    """Koranada lo nota (D21 a), se il listato lo fa: alla parola del coraggio, col bit 1 di de Hugh."""
    l = L.per_nome.get('B060_Koranada')
    if l is None or not l.mod:
        return ''
    if not any('d3:157 d3:1 FLAG' in l.codice(i) for i in range(1, l.n() + 1)):
        return ''
    it, _ = po.chiavi(l.nome, 'cour,brav')
    if it and risponde(it, 'coraggio'):
        return ' Poi Koranada, se gli chiedete del «coraggio», ve ne parla.'
    return ''


def righe_comune():
    """Le righe di comune.js con la regola delle agende: da agendaSettimana() a agendaForseNonArriva()."""
    righe = open(os.path.join(PROGETTO, 'mappa', 'web', 'assets', 'comune.js'), encoding='utf-8').read().split('\n')
    a = next(i for i, r in enumerate(righe, 1) if 'function agendaSettimana(' in r)
    b = next(i for i, r in enumerate(righe, 1) if 'function agendaForseNonArriva(' in r)
    c = next(i for i in range(b, len(righe)) if righe[i - 1].startswith('  }'))
    return '%d-%d' % (a, c)


# ----- le ricette, per il banco ----------------------------------------------------------------------------------------
U6INTERP = os.path.join(PROGETTO, 'tools', 'u6interp.py')


def listato_italiano(l, po):
    """Il testo del listato con le parole chiave e i tasti di ASKC del .po, come li mette la build (msgstr vuoto: resta
    l'inglese): cosi' l'interprete risponde alle parole italiane che dicono gli indizi."""
    fuori = []
    for r in l.righe:
        if not r.lstrip().startswith(';'):
            m = re.match(r'^(\s*)KEYWORDS "([^"]*)"\s*$', r)
            if m:
                it, _ = po.chiavi(l.nome, m.group(2))
                r = '%sKEYWORDS "%s"' % (m.group(1), it if it is not None else m.group(2))
            m = re.match(r'^(\s*)ASKC "([^"]*)"\s*$', r)
            if m:
                e = po.voci.get((l.nome + '|tasti', m.group(2)))
                r = '%sASKC "%s"' % (m.group(1), e.msgstr if e is not None and e.msgstr else m.group(2))
        fuori.append(r)
    return '\n'.join(fuori)


def esegui_ricetta(L, po, r, motore, cartella):
    """Una ricetta di RICETTE con tools/u6interp.py, nel motore 'scummvm' o 'dos', sul listato con le parole italiane:
    (bit accesi dalla conversazione [(PNG, bit)], karma, testo dell'errore o None)."""
    import subprocess
    l = L[r['listato']]
    p = os.path.join(cartella, l.nome + '.u6s')
    with open(p, 'w', encoding='latin-1', errors='replace') as f:
        f.write(listato_italiano(l, po))
    m = r.get('mondo', {})
    args = [sys.executable, U6INTERP, p, '--mondo', 'base', '--motore', motore, '--json', '--risposte',
            ','.join(r['risposte'])]
    if m.get('bit'):
        args += ['--bit', ','.join('%d:%d' % x for x in m['bit'])]
    if m.get('oggetti'):
        args += ['--oggetti', m['oggetti']]
    if m.get('oro'):
        args += ['--oro', m['oro']]
    if m.get('gargoyle'):
        args += ['--gargoyle']
    q = subprocess.run(args, capture_output=True, text=True, timeout=120, cwd=PROGETTO)
    if q.returncode:
        return [], None, (q.stderr or q.stdout).strip()[-400:]
    d = json.loads(q.stdout)
    accesi = sorted({(e[2], e[3]) for e in d.get('eventi', []) if e[0] == 'flag' and e[-1] is True})
    return accesi, d.get('karma'), None


# ----- l'elenco degli agenti dei dialoghi ----------------------------------------------------------------------------
def coppie_dell_elenco(x, fuori):
    """Le coppie (PNG, bit) che un elenco nomina: ogni oggetto con 'npc' e 'bit' (numero o lista)."""
    if isinstance(x, dict):
        n, b = x.get('npc'), x.get('bit')
        if isinstance(n, int) and not isinstance(n, bool):
            for y in (b if isinstance(b, list) else [b]):
                if isinstance(y, int) and not isinstance(y, bool):
                    fuori.add((n, y))
        for v in x.values():
            coppie_dell_elenco(v, fuori)
    elif isinstance(x, list):
        for v in x:
            coppie_dell_elenco(v, fuori)
    return fuori


def bit_nuovi_fuori_piano(L):
    """I SETF dei listati di mod/converse su bit che src/converse non accende mai e che il piano del sito non conosce
    (bit nuovi della F6.4 o di altri: il sito non li mostrerebbe). Le reazioni (reazioni.json) sono di dati_f62.py."""
    piano = {nb for m in MISSIONI for p in m['passi'] for nb in p['nuovi']} | {(47, 1)}
    reazioni = set()
    try:
        for r in json.load(open(os.path.join(PROGETTO, 'mappa', 'web', 'dati', 'reazioni.json'), encoding='utf-8'))['reazioni']:
            reazioni.add((r['npc'], r['bit']))
    except (OSError, ValueError, KeyError):
        pass
    nomi = ('A019_Lazeena', 'B024_Artegal', 'B027_Sasha', 'B073_Goodscrafter', 'B074_Healer', 'B075_Weaponsmith',
            'B076_Foodmaker', 'A040_Manrel', 'B048_Sylaina', 'B058_de_Hugh', 'B060_Koranada', 'B035_Karina',
            'A041_Penumbra', 'A047_Heftimus')
    fuori = []
    for (n, b), dove in sorted(L.indice.items()):
        if (n, b) in piano or (n, b) in reazioni or any(not l.mod for l, _ in dove):
            continue
        orig = [l for l, _ in dove if l.mod and os.path.exists(os.path.join(SRC, l.nome + '.u6s'))]
        if any(l.nome in nomi for l, _ in dove):
            vecchio = any(Listato(os.path.join(SRC, l.nome + '.u6s'), False).setf(n, b) for l in orig)
            if not vecchio and not (n == 41 and b in (1, 2, 3)):           # i contatori della veggente (F5.7)
                fuori.append('%d/%d (%s)' % (n, b, ', '.join('%s:%d' % (l.rel, i) for l, i in dove)))
    return fuori


def stati_dell_elenco(x, fuori):
    """{(PNG, bit): {'mondo'|'giocatore'}}: lo stato (§2.3) che un elenco dice per un bit, dalla prima parola del suo
    'stato_di' («mondo (Lazeena sa che Artegal vive) e giocatore (karma)» -> mondo)."""
    if isinstance(x, dict):
        n, b, s = x.get('npc'), x.get('bit'), x.get('stato_di')
        m = re.match(r'\s*(mondo|giocatore)\b', s) if isinstance(s, str) else None
        if m and isinstance(n, int) and isinstance(b, int) and not isinstance(n, bool) and not isinstance(b, bool):
            fuori.setdefault((n, b), set()).add(m.group(1))
        for v in x.values():
            stati_dell_elenco(v, fuori)
    elif isinstance(x, list):
        for v in x:
            stati_dell_elenco(v, fuori)
    return fuori


def bit_del_piano():
    """Le coppie (PNG, bit) del piano del sito: i bit nuovi della F6.4 (quelli che scrivono gli agenti dei dialoghi) e
    tutti quelli che le condizioni dei passi e dei traguardi leggono, anche dell'originale (40/7, i fiori affidati;
    116/4, il mantello a Homer); e lo stato (§2.3) dei passi con un solo bit."""
    nuovi = {nb for m in MISSIONI for p in m['passi'] for nb in p['nuovi']} | {(47, 1)}
    letti, stato = set(), {}
    for m in MISSIONI:
        for p in m['passi']:
            letti |= {(f['npc'], f['bit']) for f in foglie(p['condizione']) if f['tipo'] == 'flag'}
            if p['condizione'].get('tipo') == 'flag':
                stato[(p['condizione']['npc'], p['condizione']['bit'])] = p['stato_di']
    for t in TRAGUARDI:
        letti |= {(f['npc'], f['bit']) for f in foglie(t['condizione']) if f['tipo'] == 'flag'}
    return nuovi, nuovi | letti, stato


def confronta_elenchi(percorsi):
    """Le coppie PNG/bit degli elenchi degli agenti dei dialoghi contro il piano del sito (solo avvisi: il formato e'
    il loro). Un bit di un PNG dei fili che il piano non conosce (il bit 0, «conosciuto», si lascia: lo leggono per la
    bugia o il nome); un bit nuovo del piano che gli elenchi non nominano, se nominano il PNG; uno stato (§2.3) diverso
    da quello del passo. Dal collaudo F6.4 (9/10/2026) il piano comprende anche i bit dell'originale che le condizioni
    leggono: prima il 40/7 dei fiori, letto da Manrel e condizione del passo fiori_per_beyvin/fiori, dava un avviso a
    torto."""
    lette = []
    tutte, stati = set(), {}
    for p in percorsi:
        if os.path.exists(p):
            try:
                x = json.load(open(p, encoding='utf-8'))
            except ValueError as e:
                avvisi.append('%s: non si legge (%s)' % (p, e))
                continue
            tutte |= coppie_dell_elenco(x, set())
            for k, v in stati_dell_elenco(x, {}).items():
                stati.setdefault(k, set()).update(v)
            lette.append(os.path.relpath(p, PROGETTO))
    if not lette:
        return 'non ce ne sono ancora: valgono i listati'
    nuovi, piano, stato = bit_del_piano()
    miei = {n for n, _ in nuovi}
    for n, b in sorted(tutte):
        if n in miei and (n, b) not in piano and b != 0:
            avvisi.append('elenchi dei dialoghi: il bit %d/%d non e\' nel piano del sito' % (n, b))
    for n, b in sorted(nuovi - tutte):
        if any(x == n for x, _ in tutte):
            avvisi.append('elenchi dei dialoghi: il bit %d/%d del piano non compare negli elenchi' % (n, b))
    for (n, b), ss in sorted(stati.items()):
        if (n, b) in stato and ss != {stato[(n, b)]}:
            avvisi.append('elenchi dei dialoghi: lo stato del bit %d/%d e\' %s, nel piano del sito %s' % (
                n, b, '/'.join(sorted(ss)), stato[(n, b)]))
    return '%d coppie PNG/bit (%s)' % (len(tutte), ', '.join(lette))


# ----- dove vanno ---------------------------------------------------------------------------------------------------
ID_MISSIONI = [m['id'] for m in MISSIONI]
ID_TRAGUARDI = [t['id'] for t in TRAGUARDI]


def applica(cat, ind, missioni, traguardi, indizi):
    """Toglie le voci della F6.4 (tutte, anche quelle che oggi non entrano) e rimette quelle di oggi al loro posto."""
    quest = [q for q in cat['quest'] if q['id'] not in ID_MISSIONI]
    ids = [q['id'] for q in quest]
    i = ids.index(DOPO_MISSIONE) + 1 if DOPO_MISSIONE in ids else len(quest)
    cat['quest'] = quest[:i] + missioni + quest[i:]
    tr = [t for t in cat['traguardi'] if t['id'] not in ID_TRAGUARDI]
    tids = [t['id'] for t in tr]
    dopo = next((x for x in DOPO_TRAGUARDO if x in tids), None)
    i = tids.index(dopo) + 1 if dopo else len(tr)
    cat['traguardi'] = tr[:i] + traguardi + tr[i:]
    resto = [(k, v) for k, v in ind.items() if k.split('/')[0] not in ID_MISSIONI]
    chiavi = [k for k, _ in resto]
    i = chiavi.index(PRIMA_DEGLI_INDIZI) if PRIMA_DEGLI_INDIZI in chiavi else len(resto)
    fuori = dict(resto[:i])
    fuori.update(indizi)
    fuori.update(dict(resto[i:]))
    return cat, fuori


def controlla_ordini(cat):
    ordini = [q['ordine'] for q in cat['quest'] if q['tipo'] == 'secondaria']
    if len(ordini) != len(set(ordini)):
        sys.exit('catalogo: ordini doppi fra le secondarie: %s' % ordini)
    tit = [x['titolo'].casefold() for x in cat['quest'] + cat['traguardi']]
    doppi = sorted({t for t in tit if tit.count(t) > 1})
    if doppi:
        sys.exit('catalogo: titoli doppi %s' % doppi)
    ids = [x['id'] for x in cat['quest'] + cat['traguardi']]
    doppi = sorted({t for t in ids if ids.count(t) > 1})
    if doppi:
        sys.exit('catalogo: id doppi %s' % doppi)


def parole_nuove(L, po):
    """Le righe KEYWORDS dei listati di mod/converse toccati dalla F6.4 che src/converse non ha, con le chiavi del .po."""
    nomi = ('A019_Lazeena', 'B024_Artegal', 'B027_Sasha', 'B073_Goodscrafter', 'B074_Healer', 'B075_Weaponsmith',
            'B076_Foodmaker', 'A040_Manrel', 'B048_Sylaina', 'B058_de_Hugh', 'B060_Koranada', 'B035_Karina',
            'A041_Penumbra', 'A047_Heftimus')
    for nome in nomi:
        l = L.per_nome.get(nome)
        if l is None or not l.mod:
            continue
        orig = os.path.join(SRC, nome + '.u6s')
        vecchie = set(re.findall(r'KEYWORDS "([^"]*)"', open(orig, encoding='latin-1').read())) if os.path.exists(orig) else set()
        for i in range(1, l.n() + 1):
            k = l.parole(i)
            if k is not None and k not in vecchie:
                it, n = po.chiavi(nome, k)
                print('  %s:%d KEYWORDS "%s" -> %s' % (l.rel, i, k, '«%s» (.po:%s)' % (it, n) if it else 'non nel .po'))
        for (n, b), dove in sorted(L.indice.items()):
            for ll, i in dove:
                if ll is l and n in {x for m in MISSIONI for p in m['passi'] for x, _ in p['nuovi']} | {47}:
                    print('  %s:%d SETF %d/%d, ci portano %s' % (l.rel, i, n, b, ['%d «%s»' % (k, l.parole(k))
                                                                                   for k in l.chiavi_che_portano(i)]))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--scrivi', action='store_true', help='scrive catalogo.json e indizi.json')
    ap.add_argument('--mod', default=os.path.join(PROGETTO, 'mod', 'converse'), help='i listati modificati')
    ap.add_argument('--web', default=os.path.join(PROGETTO, 'mappa', 'web'), help='il sito (scrive in dati/)')
    ap.add_argument('--po', default=os.path.join(PROGETTO, 'traduzione', 'dialoghi.po'))
    ap.add_argument('--elenco', nargs='*', default=ELENCHI, help='gli elenchi degli agenti dei dialoghi')
    ap.add_argument('--parole', action='store_true', help='elenca le parole chiave nuove dei listati toccati')
    a = ap.parse_args()
    dati = os.path.join(a.web, 'dati')
    L = Listati(a.mod)
    po = Po(a.po)
    personaggi = json.load(open(os.path.join(dati, 'personaggi.json'), encoding='utf-8'))
    luoghi = json.load(open(os.path.join(dati, 'luoghi.json'), encoding='utf-8'))
    print('elenchi dei dialoghi: %s' % confronta_elenchi(a.elenco))
    if a.parole:
        parole_nuove(L, po)
    missioni, traguardi, indizi, saltate, saltati = costruisci(L, po, personaggi, luoghi)
    for x in bit_nuovi_fuori_piano(L):
        avvisi.append('un listato della F6.4 accende il bit %s, che il sito non conosce' % x)
    cat = json.load(open(os.path.join(dati, 'catalogo.json'), encoding='utf-8'))
    ind = json.load(open(os.path.join(dati, 'indizi.json'), encoding='utf-8'))
    cat, ind = applica(cat, ind, missioni, traguardi, indizi)
    controlla_ordini(cat)
    for m in missioni:
        for p in m['passi']:
            print('%s/%s %s: %s' % (m['id'], p['id'], json.dumps(p['condizione']), p['fonte']))
    for mid, mancano in saltate:
        print('%s: non ancora nei listati (mancano i SETF di %s): resta fuori, con i suoi indizi' % (mid, ', '.join(mancano)))
    for t in traguardi:
        print('traguardo %s: %s' % (t['id'], t['fonte']))
    for tid, perche in saltati:
        print('traguardo %s: non si scrive (%s)' % (tid, perche))
    for k, v in indizi.items():
        print('indizio %s: %s' % (k, v['fonte']))
    print('%d missioni su %d, %d traguardi su %d, %d indizi' % (len(missioni), len(MISSIONI), len(traguardi),
                                                               len(TRAGUARDI), len(indizi)))
    for x in avvisi:
        print('AVVISO: ' + x)
    testi = {'catalogo.json': json.dumps(cat, ensure_ascii=False, indent=1),          # senza a capo in fondo
             'indizi.json': json.dumps(ind, ensure_ascii=False, indent=1) + '\n'}
    for nome, t in testi.items():
        p = os.path.join(dati, nome)
        uguale = open(p, encoding='utf-8').read() == t
        print('%s: %s' % (nome, 'gia\' cosi\'' if uguale else 'scritto' if a.scrivi else 'da scrivere'))
        if a.scrivi and not uguale:
            tmp = p + '.tmp'
            with open(tmp, 'w', encoding='utf-8') as f:
                f.write(t)
            os.replace(tmp, p)
    return 0


if __name__ == '__main__':
    sys.exit(main())
