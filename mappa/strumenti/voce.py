#!/usr/bin/env python3
"""La voce del compagno di viaggio verso chi gioca: il «voi» (onda 3, 22/12/2026).

A chi gioca si da' sempre del voi, come fanno il gioco, i suoi personaggi e il manuale; il tu resta solo dentro le
citazioni («…», “…”, "…": il narratore delle scene di Origin, i PNG che si danno del tu fra loro, le canzoni) e nei testi
che scrive il giocatore. Questo strumento:

  voce.py proponi FILE.tsv     propone la conversione dal tu al voi dei testi rivolti al giocatore (passi, sintesi,
                               escluso_testo, da_fare, titoli e descrizioni dei traguardi, diario/riassunto/argomento
                               delle reazioni) e la scrive in un TSV da rileggere: chiave, esito, testo di oggi, testo
                               proposto, note
  voce.py diff FILE.tsv        le proposte come diff riga per riga, da rileggere a mano
  voce.py applica FILE.tsv     applica le proposte rilette (colonna «nuovo») ai file di dati, se il testo di oggi e'
                               ancora quello del TSV; traguardi_generali.json non lo scrive (lo genera cronista.py
                               --scrivi-generali: le proposte per i generali vanno in TRAGUARDI_GENERALI)
  voce.py controlla [WEB]      segnala il tu rivolto al giocatore nei dati del sito (fuori dalle citazioni, salvo le
                               ECCEZIONI) e i participi che danno un genere all'Avatar; esce con 1 se ne trova. Lo usa anche controlla_traguardi.py

La conversione e' una proposta: le tabelle qui sotto coprono le forme dei dati di oggi, ma un participio o un aggettivo
riferito all'Avatar («Sei arrivato», «Ti sei arreso») al voi resterebbe maschile («Siete arrivato»): il TSV lo segna
«genere», e la frase va riscritta senza participio («Avete raggiunto…»), perche' l'Avatar puo' essere donna.
"""
import csv
import json
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(QUI, '..', 'web')

# --- dove stanno i testi ------------------------------------------------------------------------------------------
# Ogni file: come si scrive (rientro, a capo finale: gli stessi di oggi, per non rimescolare i diff) e se lo si
# converte (proponi/applica) o lo si controlla soltanto.
FILE = {
    'catalogo.json': {'rientro': 1, 'capo': '', 'converti': True},
    'traguardi_nuovi.json': {'rientro': 1, 'capo': '\n', 'converti': True},
    'traguardi_generali.json': {'rientro': 1, 'capo': '', 'converti': True, 'generato': True},
    'reazioni.json': {'rientro': 1, 'capo': '\n', 'converti': True},
    'indizi.json': {'rientro': 1, 'capo': '\n', 'converti': False},
    'epiloghi.json': {'rientro': 2, 'capo': '\n', 'converti': False},
    'virtu.json': {'rientro': 2, 'capo': '\n', 'converti': False},
    'botteghe.json': {'rientro': 1, 'capo': '\n', 'converti': False},
}


def per_id(lista):
    """Gli elementi di una lista di dizionari con il loro id (o il numero, se non ce l'hanno)."""
    for k, x in enumerate(lista):
        if isinstance(x, dict):
            yield str(x.get('id', k)), x


def nodi(nome, dati):
    """(chiave, contenitore, campo) di ogni testo rivolto al giocatore del file: contenitore[campo] e' la stringa."""
    def campi(base, d, chiavi):
        for c in chiavi:
            if isinstance(d.get(c), str):
                yield base + '.' + c, d, c
    if nome == 'catalogo.json':
        for qid, q in per_id(dati.get('quest', [])):
            yield from campi('quest[%s]' % qid, q, ('sintesi', 'sintesi_tutto'))
            for k, s in enumerate(q.get('strati') or []):
                if isinstance(s, dict):
                    yield from campi('quest[%s].strati[%d]' % (qid, k), s, ('sintesi',))
            for pid, p in per_id(q.get('passi', [])):
                yield from campi('quest[%s].passi[%s]' % (qid, pid), p, ('testo', 'escluso_testo', 'da_fare'))
        for tid, t in per_id(dati.get('traguardi', [])):
            yield from campi('traguardi[%s]' % tid, t, ('titolo', 'descrizione'))
    elif nome in ('traguardi_nuovi.json', 'traguardi_generali.json'):
        for tid, t in per_id(dati):
            yield from campi('[%s]' % tid, t, ('titolo', 'descrizione'))
    elif nome == 'reazioni.json':
        for rid, r in per_id(dati.get('reazioni', [])):
            yield from campi('reazioni[%s]' % rid, r, ('diario', 'riassunto', 'argomento'))
    elif nome == 'indizi.json':
        for k, v in dati.items():
            if isinstance(v, dict) and isinstance(v.get('indizi'), list):
                for i in range(len(v['indizi'])):
                    if isinstance(v['indizi'][i], str):
                        yield '%s.indizi[%d]' % (k, i), v['indizi'], i
    elif nome == 'epiloghi.json':
        yield from campi('', dati, ('apertura', 'chiusura'))
        for sid, s in per_id(dati.get('schede', [])):
            yield from campi('schede[%s]' % sid, s, ('titolo', 'mai', 'scena'))
            for k, v in enumerate(s.get('varianti') or []):
                if isinstance(v, dict):         # 'voce' e' la citazione del gioco (il narratore dei filmati)
                    yield from campi('schede[%s].varianti[%d]' % (sid, k), v, ('testo',))
    elif nome == 'virtu.json':
        for cid, c in per_id(dati.get('cerchi', [])):
            yield from campi('cerchi[%s]' % cid, c, ('sottotitolo', 'spiega'))
            for gruppo in ('principi', 'virtu'):
                for vid, v in per_id(c.get(gruppo) or []):
                    yield from campi('cerchi[%s].%s[%s]' % (cid, gruppo, vid), v, ('perche',))
    elif nome == 'botteghe.json':
        for k, v in (dati.get('insegne') or {}).items():
            yield from campi('insegne[%s]' % k, v, ('descrizione',))
        for k, b in enumerate(dati.get('botteghe') or []):
            for j, n in enumerate(b.get('note') or []):
                yield from campi('botteghe[%d].note[%d]' % (k, j), n, ('testo',))
            for j, v in enumerate(b.get('voci') or []):
                yield from campi('botteghe[%d].voci[%d]' % (k, j), v, ('descrizione', 'nota', 'servizio'))
        for gruppo in ('assenti', 'difetti'):
            for k, v in enumerate(dati.get(gruppo) or []):
                yield from campi('%s[%d]' % (gruppo, k), v, ('testo',))


def carica(web, nome):
    with open(os.path.join(web, 'dati', nome), encoding='utf-8') as f:
        return json.load(f)


def scrivi(web, nome, dati):
    regola = FILE[nome]
    testo = json.dumps(dati, ensure_ascii=False, indent=regola['rientro']) + regola['capo']
    with open(os.path.join(web, 'dati', nome), 'w', encoding='utf-8') as f:
        f.write(testo)


# --- le citazioni restano come sono -------------------------------------------------------------------------------
CITAZIONE = re.compile(r'«[^»]*»|“[^”]*”|"[^"]*"')


def pezzi(s):
    """Il testo in pezzi (testo, citazione?): le citazioni non si toccano e non si controllano."""
    out, a = [], 0
    for m in CITAZIONE.finditer(s):
        if m.start() > a:
            out.append((s[a:m.start()], False))
        out.append((m.group(0), True))
        a = m.end()
    if a < len(s):
        out.append((s[a:], False))
    return out


# --- le tabelle ---------------------------------------------------------------------------------------------------
# imperativi di seconda singolare (all'inizio di una frase o dopo «e», «poi», «o», una virgola) e il loro plurale
IMPERATIVI = {
    'abbatti': 'abbattete', 'accampati': 'accampatevi', 'accogli': 'accogliete', 'accompagna': 'accompagnate',
    'accumula': 'accumulate', 'affida': 'affidate', 'alza': 'alzate', 'arrenditi': 'arrendetevi', 'arriva': 'arrivate',
    'ascolta': 'ascoltate', 'ascoltala': 'ascoltatela', 'assaggia': 'assaggiate', 'attingi': 'attingete',
    'attraversa': 'attraversate', 'batti': 'battete', 'bevi': 'bevete', 'cadi': 'cadete', 'cambia': 'cambiate',
    'chiacchiera': 'chiacchierate', 'chiama': 'chiamate', 'chiedi': 'chiedete', 'chiudi': 'chiudete',
    'comincia': 'cominciate', 'compi': 'compite', 'completa': 'completate', 'compra': 'comprate', 'congeda': 'congedate',
    'controlla': 'controllate', 'desidera': 'desiderate', 'oscura': 'oscurate', 'pagane': 'pagatene',
    'congedati': 'congedatevi', 'conosci': 'conoscete', 'consegnagli': 'consegnategli', 'convinci': 'convincete',
    'dai': 'date', "di'": 'dite', 'disegna': 'disegnate', 'disturba': 'disturbate', 'dona': 'donate', 'entra': 'entrate',
    'esci': 'uscite', 'esplora': 'esplorate', 'esprimi': 'esprimete', 'evoca': 'evocate', 'fai': 'fate',
    'fallo': 'fatelo', 'fatti': 'fatevi', 'ferma': 'fermate', 'finisci': 'finite', 'gioca': 'giocate', 'gira': 'girate',
    'guadagna': 'guadagnate', 'guarda': 'guardate', 'guardati': 'guardatevi', 'impara': 'imparate',
    'incontra': 'incontrate', 'intasca': 'intascate', 'irrita': 'irritate', 'lancia': 'lanciate', 'lascia': 'lasciate',
    'lasciati': 'lasciatevi', 'leggi': 'leggete', 'mangia': 'mangiate', 'mantieni': 'mantenete', 'medita': 'meditate',
    'metti': 'mettete', 'monta': 'montate', 'naviga': 'navigate', 'ottieni': 'ottenete', 'paga': 'pagate',
    'parla': 'parlate', 'passa': 'passate', 'percorri': 'percorrete', 'perdi': 'perdete', 'pesca': 'pescate',
    'porta': 'portate', 'possiedi': 'possedete', 'prendi': 'prendete', 'preparati': 'preparatevi',
    'presentati': 'presentatevi', 'procurati': 'procuratevi', 'prometti': 'promettete', 'pronuncia': 'pronunciate',
    'prova': 'provate', 'raggiungi': 'raggiungete', 'regala': 'regalate', 'resta': 'restate',
    'restituisci': 'restituite', 'ricevi': 'ricevete', 'ricompari': 'ricomparite', 'ricordati': 'ricordatevi',
    'ridai': 'ridate', 'riempi': 'riempite', 'rifila': 'rifilate', 'rifiuta': 'rifiutate', 'rifiutati': 'rifiutatevi',
    'rimanda': 'rimandate', 'rimetti': 'rimettete', 'riposa': 'riposate', 'riporta': 'riportate',
    'rispondi': 'rispondete', 'ritrova': 'ritrovate', 'ritrovati': 'ritrovatevi', 'riunisci': 'riunite',
    'rompi': 'rompete', 'saluta': 'salutate', 'sali': 'salite', 'sbarca': 'sbarcate', 'sblocca': 'sbloccate',
    'scava': 'scavate', 'scendi': 'scendete', 'scopri': 'scoprite', 'scrivi': 'scrivete', 'senti': 'sentite',
    'seppellisci': 'seppellite', 'sfida': 'sfidate', 'sii': 'siate', 'sopravvivi': 'sopravvivete', 'spara': 'sparate',
    'spegni': 'spegnete', 'spendi': 'spendete', 'strizza': 'strizzate', 'suona': 'suonate', 'supera': 'superate',
    'tenta': 'tentate', 'tocca': 'toccate', 'torna': 'tornate', 'trascorri': 'trascorrete', 'trasforma': 'trasformate',
    'trova': 'trovate', 'usa': 'usate', 'vendi': 'vendete', 'viaggia': 'viaggiate', 'visita': 'visitate',
    'vola': 'volate',
}
# forme che sono seconda singolare dovunque stiano (indicativo, congiuntivo, pronomi, infiniti col «ti»)
SEMPRE = {
    'hai': 'avete', "l'hai": "l'avete", 'puoi': 'potete', 'vuoi': 'volete', 'devi': 'dovete', 'sai': 'sapete',
    'capisci': 'capite', 'conoscessi': 'conosceste', 'mettessi': 'metteste', 'ti': 'vi', 'tu': 'voi',
    'tuo': 'vostro', 'tua': 'vostra', 'tuoi': 'vostri', 'tue': 'vostre',
    'aiutarti': 'aiutarvi', 'arrenderti': 'arrendervi', 'darti': 'darvi', 'dirti': 'dirvi', 'farti': 'farvi',
    'muoverti': 'muovervi', 'permetterti': 'permettervi', 'seguirti': 'seguirvi', 'ucciderti': 'uccidervi',
    'fartela': 'farvela', 'mostrarti': 'mostrarvi', 'raccontarti': 'raccontarvi', 'chiederti': 'chiedervi',
    'portarti': 'portarvi', 'tenerti': 'tenervi', 'vederti': 'vedervi', 'riportarti': 'riportarvi',
}
# forme di seconda singolare che possono essere anche altro («sei» e' anche il numero, «porti» il plurale di porto,
# «dai» la preposizione): si convertono, ma il TSV le segna «dubbio» da rileggere
DUBBIE = {
    'porti': 'portate', 'parli': 'parlate', 'rubi': 'rubate', 'fai': 'fate',
    'vai': 'andate', 'ricevi': 'ricevete', 'senti': 'sentite', 'perdi': 'perdete', 'bevi': 'bevete',
    'scopri': 'scoprite', 'sali': 'salite', 'trovi': 'trovate', 'arrivi': 'arrivate', 'entri': 'entrate',
    'conosci': 'conoscete', 'torni': 'tornate', 'vedi': 'vedete', 'chiedi': 'chiedete',
}
# «te» come pronome: «te lo» e simili diventano «ve lo», altrimenti «voi»
TE_CLITICO = {'lo', 'la', 'li', 'le', 'ne'}
PAROLA = re.compile(r"[A-Za-zÀ-ÿ]+(?:'[A-Za-zÀ-ÿ]*)?")
# preposizioni dopo cui «te» e' sempre «voi» («da te la lingua»: la e' l'articolo, non il pronome)
PREPOSIZIONI = {'a', 'da', 'di', 'in', 'con', 'per', 'su', 'tra', 'fra', 'come', 'senza', 'verso', 'contro'}
# «sei» e' il numero se dopo c'e' un plurale o se viene da «tutti e», «delle», «le»...
PRIMA_DEL_NUMERO = {'e', 'di', 'delle', 'dei', 'degli', 'le', 'i', 'gli', 'ai', 'alle', 'agli', 'tutte', 'tutti', 'coi'}
AVVERBI = {'davanti', 'qui', 'li', 'lì', 'già', 'ancora', 'sempre', 'mai', 'oggi', 'ora', 'poi', 'pure', 'anche'}


def maiuscola_come(modello, parola):
    if modello[:1].isupper():
        return parola[:1].upper() + parola[1:]
    return parola


def a_inizio(prima, istruzione):
    """Se una parola preceduta da 'prima' (il testo fino a li') sta dove puo' stare un imperativo: all'inizio di una
    frase; in un'istruzione (un testo che comincia con un imperativo, come le descrizioni dei traguardi) anche dopo una
    virgola, «e», «poi», «o», «almeno». Fuori dalle istruzioni «Iolo, il bardo, parla…» e' un indicativo."""
    t = prima.rstrip()
    if not t:
        return True
    if t[-1] in '.!?:;—–':
        return True
    if istruzione and (t.endswith(',') or re.search(r'(?:^|\s)(?:e|E|poi|o|almeno|e poi)$', t)):
        return True
    return False


def istruzione(s):
    """Se il testo comincia con un imperativo di seconda singolare (le descrizioni dei traguardi)."""
    m = PAROLA.search(s)
    return bool(m) and m.start() == len(s) - len(s.lstrip()) and m.group(0).lower() in IMPERATIVI


def numero_sei(prima, dopo):
    """Se «sei» e' il numero: preceduto da «e», «delle»... o seguito da un plurale."""
    p = PAROLA.findall(prima)
    d = PAROLA.findall(dopo)
    if p and p[-1].lower() in PRIMA_DEL_NUMERO:
        return True
    if d and (d[0].lower() in ('le', 'i', 'gli') or (d[0][-1:] in 'ie' and d[0].lower() not in AVVERBI)):
        return True
    return False


def converti_pezzo(s, note, prima_del_pezzo='', ist=False):
    """Converte un pezzo fuori dalle citazioni; note raccoglie i dubbi. ist: il testo intero e' un'istruzione."""
    out, a = [], 0
    for m in PAROLA.finditer(s):
        w = m.group(0)
        out.append(s[a:m.start()])
        a = m.end()
        lw = w.lower()
        prima = prima_del_pezzo + ''.join(out)
        nuovo = None
        if lw in IMPERATIVI and a_inizio(prima, ist):
            nuovo = IMPERATIVI[lw]
        elif lw in SEMPRE:
            nuovo = SEMPRE[lw]
        elif lw == 'te':
            dopo = PAROLA.match(s[a:].lstrip())
            prec = PAROLA.findall(prima)
            if dopo and dopo.group(0).lower() in TE_CLITICO and not (prec and prec[-1].lower() in PREPOSIZIONI):
                nuovo = 've'
            else:
                nuovo = 'voi'
        elif lw == 'sei':
            if not numero_sei(prima, s[a:]):
                nuovo = 'siete'
                note.add('dubbio: «%s»' % w)
        elif lw in DUBBIE:
            nuovo = DUBBIE[lw]
            note.add('dubbio: «%s»' % w)
        out.append(maiuscola_come(w, nuovo) if nuovo else w)
    out.append(s[a:])
    return ''.join(out)


# essere + participio riferito a chi gioca: l'Avatar puo' essere donna («Siete arrivato/arrivati»)
GENERE = re.compile(r"\b(?:vi )?(?:siete|eravate|foste|sarete|siate)\s+(?:già\s+|ancora\s+|appena\s+|mai\s+|sempre\s+)?"
                    r"((?!appost)[a-zà-ù]{2,}(?:at|ut|it|es|rt|st)[oaie]|sol[oaie]|pront[oaie])\b", re.I)


def converti(s):
    """(testo al voi, note): le note dicono che cosa rileggere."""
    note = set()
    out = []
    ist = istruzione(s)
    for p, citazione in pezzi(s):
        out.append(p if citazione else converti_pezzo(p, note, ''.join(out), ist))
    nuovo = ''.join(out)
    for m in GENERE.finditer(nuovo):
        note.add('genere: «%s»' % m.group(0))
    return nuovo, note


# --- il controllo --------------------------------------------------------------------------------------------------
# testi che hanno il tu e non parlano al giocatore: (file, chiave) e perche'. Le citazioni non servono qui (non si
# controllano mai): questi sono i testi senza virgolette che danno del tu a qualcun altro.
ECCEZIONI = {
    ('catalogo.json', 'traguardi[pace_quenton].titolo'): 'parla allo spirito di Quenton, non al giocatore',
}
# terze persone che sembrano imperativi, all'inizio di una nota o dopo un punto e virgola: il testo esatto
FRASI_ECCEZIONI = [
    "Paga l'Avatar",                    # indizi, Arturos: paga l'Avatar (non «pagate»)
    'compra l\'oro grezzo',             # botteghe, l'insegna della zecca: la zecca compra
    'Cambia tutte le pepite',           # botteghe, la zecca cambia
    'paga chi porta', 'paga chi si sceglie',   # botteghe: chi paga il lavoro
    'Dai tre principi',                 # virtu: la preposizione
]
# infiniti con il «ti» attaccato («dirti», «arrenderti»); le parole in -rti che non lo sono
INFINITI_TI = re.compile(r'[a-zà-ù]+(?:ar|er|ir|rr)ti', re.I)
NON_INFINITI = {'aperti', 'riaperti', 'coperti', 'ricoperti', 'scoperti', 'esperti', 'inesperti', 'deserti', 'inerti',
                'forti', 'morti', 'porti', 'sorti', 'torti', 'corti', 'orti', 'parti', 'certi', 'incerti', 'offerti',
                'sofferti', 'concerti', 'insorti', 'risorti', 'accorti', 'smorti', 'assorti', 'conforti', 'trasporti',
                'rapporti', 'supporti', 'riporti', 'ritorti', 'contorti', 'distorti', 'avverti', 'diverti'}


def tu_nel_pezzo(s, prima='', ist=False):
    """Le forme del tu di un pezzo fuori dalle citazioni (prima: il testo che lo precede; ist: istruzione)."""
    trovate = []
    for m in PAROLA.finditer(s):
        w = m.group(0)
        lw = w.lower()
        prec = prima + s[:m.start()]
        if lw in SEMPRE or lw == 'te':
            trovate.append(w)
        elif lw in IMPERATIVI and ist and a_inizio(prec, ist) and not any(
                f.startswith(w) and (prec + s[m.start():]).find(f) >= 0 for f in FRASI_ECCEZIONI):
            trovate.append(w)
        elif INFINITI_TI.fullmatch(w) and lw not in NON_INFINITI:
            trovate.append(w)
        elif lw == 'sei' and not numero_sei(prec, s[m.end():]):
            trovate.append(w)
    return trovate


def tu_in(s):
    """Le forme del tu di un testo, fuori dalle citazioni."""
    out, prima, ist = [], '', istruzione(s)
    for p, citazione in pezzi(s):
        if not citazione:
            out += tu_nel_pezzo(p, prima, ist)
        prima += p
    return out


def genere_in(s):
    """I participi e gli aggettivi che danno un genere all'Avatar («siete arrivato»), fuori dalle citazioni."""
    return [m.group(0) for p, citazione in pezzi(s) if not citazione for m in GENERE.finditer(p)]


def controlla(web=WEB, stampa=True):
    """Gli errori: (file, chiave, forme, testo) per ogni testo con il tu fuori dalle citazioni."""
    errori = []
    for nome in FILE:
        try:
            dati = carica(web, nome)
        except (OSError, ValueError):
            continue
        for chiave, cont, campo in nodi(nome, dati):
            forme = tu_in(cont[campo]) + genere_in(cont[campo])
            if forme and (nome, chiave) not in ECCEZIONI:
                errori.append((nome, chiave, forme, cont[campo]))
    if stampa:
        for nome, chiave, forme, testo in errori:
            print('%s %s: %s | %s' % (nome, chiave, ', '.join(forme), testo))
    return errori


# --- proponi, diff, applica ----------------------------------------------------------------------------------------
CAMPI_TSV = ['file', 'chiave', 'esito', 'vecchio', 'nuovo', 'note']


def proponi(web, uscita):
    righe = []
    for nome, regola in FILE.items():
        if not regola['converti']:
            continue
        dati = carica(web, nome)
        for chiave, cont, campo in nodi(nome, dati):
            if (nome, chiave) in ECCEZIONI:
                continue
            vecchio = cont[campo]
            nuovo, note = converti(vecchio)
            if nuovo == vecchio and not note:
                continue
            esito = 'genere' if any(n.startswith('genere') for n in note) else 'dubbio' if note else 'auto'
            righe.append({'file': nome, 'chiave': chiave, 'esito': esito, 'vecchio': vecchio, 'nuovo': nuovo,
                          'note': '; '.join(sorted(note))})
    with open(uscita, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, CAMPI_TSV, delimiter='\t', quoting=csv.QUOTE_NONE, escapechar='\\', lineterminator='\n')
        w.writeheader()
        w.writerows(righe)
    quanti = {}
    for r in righe:
        quanti[r['esito']] = quanti.get(r['esito'], 0) + 1
    print('%d proposte in %s: %s' % (len(righe), uscita, ', '.join('%s %d' % kv for kv in sorted(quanti.items()))))


def leggi_tsv(percorso):
    with open(percorso, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE, escapechar='\\'))


def diff(percorso):
    for r in leggi_tsv(percorso):
        if r['vecchio'] == r['nuovo']:
            continue
        print('@@ %s %s [%s]%s' % (r['file'], r['chiave'], r['esito'], ' ' + r['note'] if r['note'] else ''))
        print('- ' + r['vecchio'])
        print('+ ' + r['nuovo'])


def applica(web, percorso):
    righe = leggi_tsv(percorso)
    per_file = {}
    for r in righe:
        per_file.setdefault(r['file'], {})[r['chiave']] = r
    cambiati, saltati, generali = 0, [], []
    for nome, voci in per_file.items():
        if nome not in FILE or not FILE[nome]['converti']:
            saltati.append('%s: file che non si converte' % nome)
            continue
        dati = carica(web, nome)
        toccato = False
        visti = set()
        for chiave, cont, campo in nodi(nome, dati):
            r = voci.get(chiave)
            if r is None:
                continue
            visti.add(chiave)
            if cont[campo] == r['nuovo']:
                continue
            if cont[campo] != r['vecchio']:
                saltati.append('%s %s: il testo di oggi non e\' piu\' quello del TSV' % (nome, chiave))
                continue
            if FILE[nome].get('generato'):
                generali.append(r)
                continue
            cont[campo] = r['nuovo']
            toccato = True
            cambiati += 1
        for chiave in set(voci) - visti:
            saltati.append('%s %s: chiave che non c\'e\' piu\'' % (nome, chiave))
        if toccato:
            scrivi(web, nome, dati)
    print('%d testi cambiati' % cambiati)
    for s in saltati:
        print('saltato: ' + s)
    if generali:
        print('%d testi di traguardi_generali.json da cambiare in cronista.py (TRAGUARDI_GENERALI):' % len(generali))
        for r in generali:
            print('  %s: %r -> %r' % (r['chiave'], r['vecchio'], r['nuovo']))
    return 1 if saltati else 0


def main(argv):
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__)
        return 0
    cmd, resto = argv[0], argv[1:]
    if cmd == 'controlla':
        errori = controlla(os.path.abspath(resto[0]) if resto else WEB)
        print('voce: %d testi da rivedere (il tu, o un participio col genere, fuori dalle citazioni)' % len(errori))
        return 1 if errori else 0
    if cmd not in ('proponi', 'diff', 'applica') or len(resto) != 1:
        print('voce.py: serve un comando fra proponi, diff e applica con il suo FILE.tsv, o controlla (vedi --help)',
              file=sys.stderr)
        return 2
    if cmd == 'applica':
        return applica(WEB, resto[0])
    if cmd == 'proponi':
        proponi(WEB, resto[0])
    else:
        diff(resto[0])
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
