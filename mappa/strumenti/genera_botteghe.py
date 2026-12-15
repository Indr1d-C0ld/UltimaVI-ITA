#!/usr/bin/env python3
"""Il listino delle botteghe del sito (web/dati/botteghe.json, F6.6; mappa/studio/PROGETTO_F6.md §3.8, D35-D41).

Esegue i listati dei dialoghi di oggi con l'interprete (tools/u6interp.py; mod/converse prevale su src/converse, come
nella build) in alcuni mondi finti, ne ricava le voci di listino (che cosa si compra, si vende, si fa fare, a che prezzo
e a quali condizioni), aggiunge i nomi italiani, le citta', le ore al banco dalle agende, e applica le correzioni scritte a
mano (mappa/manuale/botteghe_correzioni.json, ognuna con la sua fonte). La ricerca da cui nasce e' in
mappa/studio/_lavoro/f6/botteghe.md (§3 il metodo, §9 il formato, §11 lo spoiler); il prototipo in
mappa/studio/_lavoro/f6/prove/botteghe/ (estrai.py, formato.py).

    python3 mappa/strumenti/genera_botteghe.py                 # scrive web/dati/botteghe.json
    python3 mappa/strumenti/genera_botteghe.py --controlla     # non scrive: dice che cosa e' cambiato (esce con 1)
    python3 mappa/strumenti/genera_botteghe.py --mostra Anya,Budo   # il listino di alcune botteghe, una riga per voce
    python3 mappa/strumenti/genera_botteghe.py --impronte      # riscrive le impronte delle righe citate dalle correzioni
    python3 mappa/strumenti/genera_botteghe.py --uscita F      # scrive altrove (per confrontare senza toccare il sito)

Opzioni: --processi N (di serie 6), --cache DIR (di serie ~/.cache/u6mappa/botteghe: i risultati dell'interprete per
listato, rifatti quando cambia il listato, l'interprete, la scorta del PNG o questo strumento), --senza-cache.
La prima volta, o dopo un cambio dell'interprete, la visita dei 84 listati prende due-tre minuti; con la cache, due secondi.

--controlla (dopo ogni build che tocca un dialogo, come genera_bestiario.py --controlla):
  1. i listati cambiati rispetto a quelli da cui e' stato scritto il file (l'impronta di ogni listato sta nel file:
     «impronta», sha1 dei primi 12 caratteri), quelli che ora muovono oro e prima no, e viceversa;
  2. le correzioni a mano che citano righe cambiate: ogni correzione ha la «fonte» (listato:righe) e l'«impronta» di
     quelle righe com'erano quando e' stata scritta; se il testo delle righe non e' piu' quello, la correzione va riletta
     (e poi --impronte). Una correzione che non trova piu' la sua voce e' un errore anche senza --controlla: lo
     strumento non scrive;
  3. il file rifatto in memoria contro quello scritto: le botteghe e le voci che cambierebbero.
  Esce con 0 solo se tutto torna.

Il file (web/dati/botteghe.json)
================================
Contiene nomi tradotti e voci di menu presi da traduzione/dialoghi.po e da dati/nomi_oggetti.json: testo Origin
tradotto, come personaggi.json e catalogo.json. Resta nel sito privato, mai in un repository pubblico.

Alla radice:
  versione        2 (la 1 era l'esempio della ricerca, botteghe.md:420-457)
  fonti           da dove viene: interprete, correzioni, listati
  insegne         {id: {nome, obj, descrizione}}: le insegne (obj e' l'oggetto la cui tessera fa da insegna sulla Mappa)
  botteghe        una per personaggio che commercia, in ordine di numero (sotto)
  giri            i giri di denaro: si compra da uno e si rivende a un altro per di piu' (D39: il gioco resta com'e', il
                  sito li mostra solo con «Tutto»: spoiler 2). Calcolati dai listini, non scritti a mano: uno per oggetto,
                  {id, obj, nome, compra: [chi lo vende piu' a buon mercato], rivende: [chi lo ricompra per di piu'], ogni
                  voce {png, nome, citta, prezzo al pezzo, fonte}, guadagno (al pezzo, il massimo), stessa_citta, spoiler}
  difetti         difetti di prezzo dell'originale, ancora presenti o corretti nella mod: {id, testo, stato, png, fonte,
                  spoiler 2} (dalle correzioni)
  assenti         che cosa non c'e' (addestratori, traghetti, prezzi legati al karma, Aiuto e Armageddon): {cosa, testo, fonte,
                  spoiler, scopre, breve}. spoiler (0-2, di serie 2) e' il livello da cui la voce si legge intera, scopre il
                  passo che la scopre prima; sotto, in breve: «breve» se c'e', se no il testo senza le parentesi (manuale.js,
                  testoA). Dal 1/12/2026 addestratori, traghetti e karma valgono 0 (con «Nessuno» la pagina toglie i nomi di
                  chi non si e' incontrato), Aiuto e Armageddon 2 con lo scopre di fuochi_fatui/campione
  prove           le prove nel gioco che riguardano i prezzi, se le correzioni ne portano: {sigla: {titolo, esito, fonte}}

Una bottega:
  png, nome       il numero del personaggio e il nome italiano (dati/personaggi.json)
  dialogo         il nome del listato (A015_Anya); listato il percorso usato (mod/converse/... o src/converse/...);
                  impronta lo sha1 (12 caratteri) di quel listato; mod vero se viene da mod/converse
  citta, luogo    la citta' per i filtri (la zona dell'album, genera_album.py, con i nomi di dati/luoghi.json; fuori dalle
                  zone i «dintorni» dell'album, poi le correzioni) e, se serve, il posto preciso in parole
  insegna         una chiave di «insegne»; mestiere: il mestiere in parole («fornaio», «vinaio»...), facoltativo
  regola          quando vende: 'lavora' (solo coi lavori di «lavori», il dialogo li controlla: variabile 32),
                  'sveglio' (sempre, purche' non dorma: a letto non si parla, core/events.cpp:603-609), 'non_durante'
                  (sempre tranne i «lavori_vietati» e il sonno)
  lavori, lavori_vietati   i numeri dei lavori (0x90 = 144 lavora, 0x91 = 145 dorme... actors/u6_work_types.h)
  banco           le ore al banco, dall'agenda (dati/personaggi.json, con la regola del gioco, che segue il giorno della
                  settimana): [{da, a, lavoro: [...], x, y, z}] con le ore di inizio e di fine (a escluso; a < da
                  vuol dire oltre la mezzanotte). Se l'agenda ha voci legate a un giorno della settimana (zingari,
                  Mandrake, Thindle) ogni fascia ha anche giorno (1-7, il giorno dell'inizio) e, se finisce un altro
                  giorno, giorno_a; le fasce uguali in piu' giorni sono una sola, coi giorni in «giorni» (Thindle:
                  13-20 i giorni 1-6, 13-19 il 7º, perche' alle 19 del 7º va a cena). Le pagine che vogliono sapere «aperta adesso» usano U6.Agenda (assets/comune.js)
                  con la regola della bottega: e' la stessa cosa calcolata ora per ora
  chiude_se       {png, raggio, testo, fonte}: chi, stando vicino, tiene chiuso il bancone (Dr Cat e Taynith)
  spoiler         solo se tutte le voci hanno spoiler 1 o 2: il piu' basso (Wanda, che ha solo una voce di «Tutto»). Con
                  «Nessuno» le pagine mostrano solo le botteghe dei personaggi gia' incontrati (bit 0, la regola dei
                  Personaggi; D38): non serve un campo
  mestiere        il mestiere in parole, dove l'insegna non basta (dalle correzioni)
  note            [{testo, spoiler, fonte}]: note della bottega (dalle correzioni)
  voci            il listino (sotto)

Una voce:
  tipo            vende (il PNG vende), compra (il PNG compra da te), atto (vende dalla sua scorta: atti delle navi, la
                  mappa di Arturos), lavorazione (porti un oggetto e oro, ne ricevi un altro), servizio (cura,
                  antidoto, resurrezione, letto, cavallo), consulto (paghi per sapere qualcosa: indovini, notizie),
                  offerta (dai quanto vuoi), paga (il PNG ti paga), gioco (scommessa), furto (oro che sparisce)
  obj, qual       l'oggetto (e la qualita', solo se conta: incantesimi, libri, atti) che si riceve o si vende
  nome            il nome italiano (dati/nomi_oggetti.json; per gli incantesimi «incantesimo «Luce» (1° cerchio)»)
  menu            la voce del dialogo tradotta (dialoghi.po: le tabelle «|tabella», o il menu numerato del testo)
  porta           [{obj, qual, qta, nome}]: che cosa si consegna (si vende al PNG, si fa lavorare)
  servizio        cura, antidoto, resurrezione, letto, cavallo; dalle correzioni anche compagnia e spettacolo
  prezzo          in monete; oppure prezzi (contrattazione: dal primo all'ultimo) o formula (in parole), con prezzo_max e
                  prezzo_min (sotto il quale rifiuta) e peso: [[portata libera in pietre, prezzo], ...] calcolato
                  dall'interprete coi pesi veri e le regole di ScummVM (prezzi_col_peso; il libro di Dr Cat)
  per             il prezzo vale per un lotto di tanti pezzi (frecce e dardi: 12); al_pezzo vero se si sceglie quanti
  per_persona     il prezzo vale per ogni membro della compagnia (locande)
  colletta        se chi paga non basta, la compagnia raccoglie l'oro membro per membro
  paga            chi paga: avatar, membro (il dialogo chiede «chi di voi?»), portatore (chi porta l'oggetto o il corpo)
  prezzo_soci     un secondo prezzo, con la condizione in «condizione» e il passo in «missione» (Budo); spoiler_soci e
                  scopre_soci: come spoiler e scopre, ma solo per prezzo_soci e la sua condizione (la voce resta visibile)
  una_volta       si compra una volta sola (un bit del PNG si accende); scorta: quanti pezzi il PNG ne ha (atti:
                  dalla sua scorta nel salvataggio del pacchetto; per le navi le qualita' sotto 128 sono navi, da 128
                  scialuppe)
  condizione      in parole (un'impresa, un oggetto, un bit); missione: il passo del catalogo «missione/passo» che la
                  sblocca o a cui la voce appartiene
  descrizione     che cosa si paga, in parole (consulti, offerte, servizi)
  nota            una nota in parole; omaggio: la merce in piu' che si riceve (Cullen)
  gratis_se       {sotto, karma_min, testo}: i guaritori curano gratis chi si cura se ha addosso meno di «sotto» monete
                  (il prezzo; contano le sue, non quelle della compagnia: A026_Tiberius.u6s:190,200,208-217), col
                  karma almeno karma_min. karma_min si calcola coi mondi senza monete ai due lati di ogni soglia del
                  karma letta dal dialogo; «sotto» lo conferma gratis_sotto (quattro conversazioni: chi si cura con
                  prezzo - 1 monete e il compagno ricco, lo stesso rispondendo di no, chi si cura col prezzo giusto, il
                  compagno ferito con prezzo - 1 monete e l'Avatar ricco). Se la conferma non torna resta la forma
                  vecchia {oro: 0, karma_min, testo} con da_rivedere
  spoiler         0 (di serie), 1 o 2, come il livello unico del sito (D19, COMPONENTI.md «Livello di spoiler»; D38):
                  1 = con «Prudente» la voce si vede col solo nome (niente prezzo ne' dettagli) finche' il passo di
                  «scopre» (o, se manca, di «missione») non e' compiuto; 2 = solo con «Tutto»
  scopre          il passo del catalogo («missione/passo») che scopre una voce di spoiler 1
  spoiler_prezzi  2 se l'elenco dei prezzi di una contrattazione e' da nascondere fino a «Tutto» (Le'nard: con «Prudente»
                  si vede il primo prezzo e «contrattabile»)
  fonte           le righe del listato (percorso:righe) da cui viene il prezzo
  mano            vero se la voce viene, o e' stata ritoccata, dalle correzioni
  da_rivedere     una voce con prezzi che lo strumento non sa ridurre e che nessuna correzione ha ancora sistemato (nel
                  file di oggi non ce n'e' nessuna: se compare dopo una build, va scritta una correzione)

Rispetto alla forma proposta dalla ricerca (botteghe.md:459-473) cambia poco: «prezzo_con_bit» e' diventato prezzo_soci
con la condizione; le fonti hanno il percorso intero (mod/ o src/), perche' lo stesso nome indica due file; «gioco» e
«furto» sono tipi; «scorta», «chiude_se», «spoiler_prezzi», «spoiler_soci», «scopre», «mestiere», «luogo»
e «peso» sono nuovi; i giri sono calcolati.

Merci e prezzi stanno nei CONVERSE.A/B della build. Cio' che non viene dai dialoghi (le ore col giorno della settimana;
il libro di Dr Cat, che dipende dal peso) e' detto nelle voci.
"""
import argparse
import glob
import hashlib
import json
import os
import re
import sys
import time
from collections import defaultdict
from fractions import Fraction

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.normpath(os.path.join(QUI, '..', '..'))
sys.path.insert(0, os.path.join(RADICE, 'tools'))
import u6interp as ui  # noqa: E402
import u6po  # noqa: E402

SRC = os.path.join(RADICE, 'src', 'converse')
MOD = os.path.join(RADICE, 'mod', 'converse')
WEB = os.path.join(RADICE, 'mappa', 'web')
DATI = os.path.join(WEB, 'dati')
CORREZIONI = os.path.join(RADICE, 'mappa', 'manuale', 'botteghe_correzioni.json')
USCITA = os.path.join(DATI, 'botteghe.json')
PO = os.path.join(RADICE, 'traduzione', 'dialoghi.po')
CACHE = os.path.join(os.environ.get('XDG_CACHE_HOME') or os.path.expanduser('~/.cache'), 'u6mappa', 'botteghe')
VERSIONE_MONDI = '2'        # cambia quando cambiano i mondi o la visita: la cache si rifa'

ORO = ui.ORO
INCANTESIMO = 58
ESCLUSI = {4: 'Iolo divide l\'oro della compagnia, non vende (src/converse/A004_Iolo.u6s:451-569; botteghe.md:37-38)'}
SERVIZI = {'heal': 'cura', 'cure': 'antidoto', 'resurrect': 'resurrezione', 'sleep': 'letto', 'horse': 'cavallo'}
DORME = 0x91


def rel(p):
    return os.path.relpath(p, RADICE)


def sha(testo):
    return hashlib.sha1(testo.encode('latin-1', 'replace') if isinstance(testo, str) else testo).hexdigest()[:12]


# --- i listati ---------------------------------------------------------------------------------------------------

def listati_con_oro():
    """I listati di oggi che muovono oro (DELETE, NEW o GIVE dell'oggetto 88), mod/converse prima di src/converse.
    {nome: percorso}."""
    out = {}
    for f in sorted(glob.glob(os.path.join(SRC, '*.u6s'))):
        base = os.path.basename(f)
        g = os.path.join(MOD, base)
        path = g if os.path.exists(g) else f
        txt = open(path, encoding='latin-1').read()
        if re.search(r'^\s+(DELETE|NEW)\b.*\bd3:88\b', txt, re.M) or re.search(r'^\s+GIVE d3:88\b', txt, re.M):
            out[base[:-4]] = path
    return out


def impronta_file(path):
    return sha(open(path, 'rb').read())


def righe_di(path):
    return open(path, encoding='latin-1').read().split('\n')


# --- i mondi -----------------------------------------------------------------------------------------------------

def mondo(npc, scorta, wt, compagnia=(1, 2), oro=5000, tutto=False, chi_tutto=None, bit_propri=0, bit_altri=0,
          karma=75, portata=10000, nome=''):
    """Un mondo con le convenzioni della ricerca (ui.World): inventari che non cambiano (stati finiti), pesi finti,
    in piu' chi_tutto (gli oggetti li porta solo un compagno) e la scorta del PNG con la qualita'."""
    m = ui.Mondo(npc=npc, compagnia=compagnia, oro=oro, tutto=tutto, chi_tutto=chi_tutto, scorta=scorta,
                 bit_propri=bit_propri, bit_altri=bit_altri, karma=karma, lavoro=wt, portata=portata,
                 muta=False, pesi_veri=False, ricerca=True, nome=nome)
    return m


def mondi(lst):
    """I mondi della ricerca (botteghe.md §3, punto 3), per ogni lavoro che il dialogo confronta con la variabile 32
    (e «un altro», 0), piu': 'compagno' (gli oggetti li porta solo Dupre: chi paga una lavorazione?) e, se il dialogo
    legge il karma, un mondo senza monete per ogni lato di ogni soglia (le cure gratis: da che karma?)."""
    scorta = ui.scorta_png(lst.npc)
    wts = sorted(lst.work_consts | {144}) if lst.work_consts else [144]
    if lst.work_consts:
        wts.append(0)
    out = []
    for wt in wts:
        def m(nome, **kw):
            out.append((nome, wt, mondo(lst.npc, scorta, wt, nome=nome, **kw)))
        m('base')
        m('oggetti', tutto=True)
        m('solo', compagnia=(1,))
        m('colletta', oro={1: 5, 2: 200, 3: 200, 4: 200}, tutto=True, compagnia=(1, 2, 3, 4))
        m('povero', oro=0, tutto=True)
        m('compagno', tutto=True, chi_tutto=(2,))
        if lst.legge_karma:
            m('karma_10', oro=0, karma=10)
            for k in lst.soglie_karma:
                m('karma_%d' % k, oro=0, tutto=True, karma=k)
        m('flag_propri', bit_propri=0xff, tutto=True)
        m('flag_altri', bit_altri=0xff, tutto=True)
        if lst.usa_cancarry:
            m('poco_peso', portata=150, tutto=True)
    return out


def chiave_cache(path, lst):
    h = hashlib.sha1()
    h.update(open(path, 'rb').read())
    h.update(open(ui.__file__, 'rb').read())
    h.update(open(os.path.join(os.path.dirname(ui.__file__), 'u6conv.py'), 'rb').read())
    h.update(repr(ui.scorta_png(lst.npc)).encode())
    h.update(VERSIONE_MONDI.encode())
    return h.hexdigest()[:16]


def visita(path, cache=CACHE):
    """Fa girare il listato in tutti i mondi; restituisce (npc, nome, lavori nel dialogo, transazioni, info).
    Con la cache (pickle per listato) si rifa' solo quando cambia qualcosa (chiave_cache)."""
    import pickle
    lst = ui.Listato(path)
    k = chiave_cache(path, lst)
    cf = None
    if cache:
        os.makedirs(cache, exist_ok=True)
        cf = os.path.join(cache, '%s.%s.pkl' % (os.path.basename(path)[:-4], 'mod' if lst.mod else 'src'))
        if os.path.exists(cf):
            try:
                c = pickle.load(open(cf, 'rb'))
                if c[0] == k:
                    return c[1]
            except Exception:
                pass
    res, info_tot = [], []
    for nome, wt, w in mondi(lst):
        t0 = time.time()
        segs, info = ui.explore(lst, w, max_inputs=6, max_states=25000, max_steps_total=3000000)
        info.update(mondo=nome, lavoro=wt, secondi=round(time.time() - t0, 1))
        info_tot.append(info)
        for t in transazioni(w, segs):
            t['mondo'] = nome
            t['lavoro'] = wt
            res.append(t)
    r = (lst.npc, lst.name, sorted(lst.work_consts), res, info_tot)
    if cf:
        pickle.dump((k, r), open(cf, 'wb'))
    return r


# --- dagli eventi alle transazioni (dal prototipo, estrai.py) ------------------------------------------------------

MENU_RE = r'(?:^|\n)\s*\(?%d[.)]\s*([^\n]+)'


def voce_menu(prima, path):
    """La voce di un menu numerato scelta con l'ultimo numero dato (cercata nel testo stampato prima di quell'input)."""
    for i in range(len(path) - 1, max(-1, len(path) - 4), -1):
        x = path[i]
        if not x.isdigit() or x == '0':
            continue
        testo = prima.get(path[:i], '')
        m = re.findall(MENU_RE % int(x), testo)
        m = [v.strip().strip('"') for v in m if '[m' not in v and '$' not in v]
        if m:
            return m[-1]
    return None


def transazioni(world, segments):
    party = set(world.party)
    out = []
    prima = {}
    for path, ev in segments:
        if path not in prima:
            prima[path] = ''.join(e[2] for e in ev if e[0] == 'text')
    for path, ev in segments:
        gold_out = defaultdict(int)
        gold_lines = []
        gold_in = 0
        g_in, g_out, serv = [], [], []
        last_text, ctx = '', ''
        flags = []
        for e in ev:
            k = e[0]
            if k == 'text':
                last_text = e[2]
            elif k == 'flag':
                flags.append((e[2], e[3], e[4], e[1]))
            elif k == 'del':
                _, line, actor, obj, q, qty, have = e
                if actor in party:
                    if obj == ORO:
                        take = min(qty, have)
                        if take > 0:
                            gold_out[actor] += take
                            gold_lines.append(line)
                            ctx = ctx or last_text
                    else:
                        g_out.append((obj, q, qty, line, 'del', actor))
            elif k == 'new':
                _, line, actor, obj, q, qty = e
                if actor in party:
                    if obj == ORO:
                        if qty > 0:
                            gold_in += qty
                            gold_lines.append(line)
                    else:
                        g_in.append((obj, q, max(qty, 1), line, 'new', actor))
            elif k == 'give':
                _, line, obj, q, frm, to = e
                if to in party and frm not in party:
                    if obj == ORO:
                        gold_in += 1
                        gold_lines.append(line)
                    else:
                        g_in.append((obj, q, 1, line, 'give', to))
                elif frm in party and to not in party:
                    g_out.append((obj, q, 1, line, 'give', frm))
            elif k in SERVIZI:
                serv.append((k, e[1]))
        tot_out = sum(gold_out.values())
        dstr = [e[2] for e in ev if e[0] == 'dstr' and e[2]]
        dstr = dstr if len(set(dstr)) == 1 else []
        menu = voce_menu(prima, path)
        if not tot_out and not gold_in:
            if serv:
                out.append(dict(tipo='gratis', path=path, serv=serv, g_in=g_in, g_out=g_out, oro=0, oro_in=0,
                                payers=[], lines=[s[1] for s in serv], testo=last_text, flags=flags, menu=None,
                                dstr=None))
            continue
        out.append(dict(path=path, oro=tot_out, oro_in=gold_in, payers=sorted(gold_out.items()),
                        g_in=g_in, g_out=g_out, serv=serv, lines=sorted(set(gold_lines)),
                        testo=ctx or last_text, flags=flags, menu=menu, dstr=dstr[-1:] or None))
    return out


def classifica(t):
    if t.get('tipo') == 'gratis':
        return 'gratis'
    oro, oro_in = t['oro'], t.get('oro_in', 0)
    if oro and t['g_in'] and t['g_out']:
        return 'lavorazione'
    if oro and t['g_in']:
        return 'atto' if any(g[4] == 'give' for g in t['g_in']) else 'vende'
    if oro_in and t['g_out'] and not oro:
        return 'compra'
    if oro and t['serv']:
        return 'servizio'
    if oro_in and not oro:
        return 'paga'
    if oro and t['g_out']:
        return 'baratto'
    if oro and oro_in:
        return 'scambio_oro'
    return 'consulto'


def firma(t, tipo):
    gi = tuple(sorted(set((g[0], g[1]) for g in t['g_in'])))
    go = tuple(sorted(set((g[0], g[1]) for g in t['g_out'])))
    sv = tuple(sorted(set(s[0] for s in t['serv'])))
    # senza merce (consulti, offerte, ricompense) la voce e' il punto del listato in cui si paga
    return (tipo, gi, go, sv, t.get('menu') if gi or go else (None if sv else min(t['lines'] or [0])))


def ultimo_numero(path):
    for x in reversed(path):
        if x.isdigit():
            return int(x)
    return None


def prezzo_di(tipo, ref, gi, go):
    """Il prezzo di una voce da un gruppo di osservazioni: fisso, al pezzo, a lotti, contrattato, offerta."""
    v = {}
    prezzi, qta, unit = [], [], []
    for o in ref:
        oro = o['oro'] if tipo not in ('compra', 'paga') else o['oro_in']
        q = sum(g[2] for g in o['g_in']) if tipo in ('vende', 'atto', 'lavorazione') else (
            sum(g[2] for g in o['g_out']) if tipo == 'compra' else 1)
        q = q or 1
        prezzi.append(oro)
        qta.append(q)
        unit.append(Fraction(oro, q))
    v['prezzi_visti'] = sorted(set(prezzi))
    if not ref:
        return v
    if not gi and not go and len(set(prezzi)) > 2 and all(
            ultimo_numero(o['path']) == (o['oro'] or o.get('oro_in')) for o in ref):
        v['offerta'] = True
        return v
    us = sorted(set(unit))
    if len(set(qta)) > 1 or (max(qta) > 1 and tipo == 'compra'):
        moda = max(set(unit), key=unit.count)
        b = min(qta)
        if moda.denominator == 1:
            v['prezzo'] = int(moda)
        elif (moda * b).denominator == 1:
            v['prezzo'] = int(moda * b)
            v['per'] = b
        if 'prezzo' in v:
            v['al_pezzo'] = True
            if len(us) > 1:
                v['_omaggio'] = sorted(set((p, q) for p, q in zip(prezzi, qta) if Fraction(p, q) != moda))[:3]
        return v
    if len(set(prezzi)) == 1:
        v['prezzo'] = prezzi[0]
        if qta[0] > 1:
            v['per'] = qta[0]
        return v
    # piu' prezzi per la stessa merce: contrattazione se i piu' bassi arrivano dopo piu' «no»
    no = {}
    for p, o in zip(prezzi, ref):
        n = sum(1 for x in o['path'] if x == 'n')
        no[p] = min(no.get(p, 99), n)
    alto, basso = max(no), min(no)
    if no[basso] > no[alto]:
        v['prezzi'] = sorted(set(prezzi), reverse=True)
        v['contrattazione'] = True
    return v


ORDINE_RIF = ('base', 'oggetti', 'compagno', 'solo', 'flag_propri', 'flag_altri')


def riduci(trans):
    """Le transazioni con la stessa firma diventano una voce; il prezzo dalle osservazioni dei mondi piu' semplici
    (base, poi con gli oggetti...), con le varianti: prezzo coi bit del PNG (sconto), per persona, chi paga, colletta,
    in quali mondi compare (condizioni), le cure gratis con il karma."""
    voci = defaultdict(list)
    for t in trans:
        voci[firma(t, classifica(t))].append(t)
    out = []
    for (tipo, gi, go, sv, _menu), obs in voci.items():
        v = dict(tipo=tipo, merce=[list(x) for x in gi], porta=[list(x) for x in go], servizi=list(sv))
        per_mondo = defaultdict(list)
        for o in obs:
            per_mondo[o['mondo']].append(o)
        ref = next((per_mondo[n] for n in ORDINE_RIF if per_mondo.get(n)), obs)
        v.update(prezzo_di(tipo, ref, gi, go))
        # un prezzo diverso quando il PNG ha i suoi bit accesi (Budo: lo sconto della gilda)
        senza = per_mondo.get('base') or per_mondo.get('oggetti')
        if senza and per_mondo.get('flag_propri') and v.get('prezzo') is not None:
            pf = prezzo_di(tipo, per_mondo['flag_propri'], gi, go)
            if pf.get('prezzo') is not None and pf['prezzo'] != v['prezzo']:
                v['prezzo_con_bit'] = pf['prezzo']
        # un prezzo che cambia con la portata (il mondo 'poco_peso'): Dr Cat e il libro di Snilwit
        if per_mondo.get('poco_peso') and v.get('prezzo') is not None:
            pp = prezzo_di(tipo, per_mondo['poco_peso'], gi, go)
            if pp.get('prezzo') is not None and pp['prezzo'] != v['prezzo']:
                v['_peso'] = True
        # per persona: compagnia di uno contro due
        solo = per_mondo.get('solo')
        if solo and 'prezzo' in v and not v.get('al_pezzo'):
            p1 = set(o['oro'] for o in solo)
            if len(p1) == 1:
                p1 = p1.pop()
                if p1 and v['prezzo'] == 2 * p1:
                    v['prezzo'] = p1
                    v['per_persona'] = True
        # chi paga
        def pagatori(lista):
            s = set()
            for o in lista:
                if len(o['payers']) == 1:
                    s.add(o['payers'][0][0])
            return s
        colletta = any(len(o['payers']) > 1 for o in obs)
        p_rif = pagatori(per_mondo.get('base', []) + per_mondo.get('oggetti', [])) or pagatori(obs)
        p_comp = pagatori(per_mondo.get('compagno', []))
        if tipo not in ('compra', 'paga', 'gratis'):
            # nel mondo 'compagno' gli oggetti li porta solo Dupre: se paga solo lui, mentre negli altri mondi paga
            # l'Avatar, paga chi porta l'oggetto che il dialogo cerca (il tronco di Aaron, il corpo, il libro di magia)
            if p_comp == {2} and p_rif <= {1}:
                v['paga'] = 'portatore'
            else:
                v['paga'] = 'avatar' if p_rif <= {1} else 'membro'
        if colletta:
            v['colletta'] = True
        v['mondi'] = sorted(per_mondo)
        m = set(v['mondi'])
        if 'oggetti' in m and 'flag_propri' not in m and tipo != 'gratis':
            v['_una_volta'] = True
        elif m <= {'flag_altri'}:
            v['_impresa'] = True
        elif 'oggetti' in m and 'base' not in m and tipo not in ('compra', 'gratis', 'lavorazione'):
            v['_con_oggetto'] = True
        if tipo == 'gratis':
            ks = sorted(int(n[6:]) for n in m if n.startswith('karma_'))
            v['_karma_gratis'] = ks
            v['_karma_basso_no'] = 'karma_10' not in m
        porta_q = sorted(set(sum(g[2] for g in o['g_out']) for o in obs if o['g_out']))
        if porta_q:
            v['porta_qta'] = porta_q
        v['lavori'] = sorted(set(o['lavoro'] for o in obs))
        v['righe'] = sorted(set(l for o in obs for l in o['lines']) | set(g[3] for o in obs for g in o['g_in'] + o['g_out']))
        v['esempio'] = list(min((o['path'] for o in ref), key=len))
        v['testo'] = (ref[0]['testo'] or '')[:200]
        menus = [o.get('menu') for o in ref if o.get('menu')] or [o['dstr'][0] for o in ref if o.get('dstr')]
        if menus:
            v['menu_en'] = max(set(menus), key=menus.count)
        v['n'] = len(obs)
        out.append(v)
    # una voce di colletta (solo nel mondo con poco oro) si fonde con la voce piena della stessa merce
    piene = {(v['tipo'], tuple(map(tuple, v['merce'])), tuple(v['servizi'])): v for v in out if 'colletta' not in v}
    fuse = []
    for v in out:
        if v.get('colletta'):
            k = (v['tipo'], tuple(map(tuple, v['merce'])), tuple(v['servizi']))
            if k in piene:
                piene[k]['colletta'] = True
                continue
        fuse.append(v)
    # le cure gratis diventano la condizione della voce a pagamento dello stesso servizio
    finali = []
    for v in fuse:
        if v['tipo'] == 'gratis':
            pagata = next((x for x in fuse if x['tipo'] == 'servizio' and x['servizi'] == v['servizi']), None)
            if pagata is not None:
                pagata['_gratis'] = v
                continue
        finali.append(v)
    return finali


# --- nomi, menu, citta', ore ---------------------------------------------------------------------------------------

class Contorno:
    """I dati del sito che servono per le voci: nomi degli oggetti e degli incantesimi, personaggi, album, luoghi, il
    .po dei dialoghi, il catalogo (per controllare i passi citati dalle correzioni)."""

    def __init__(self):
        j = lambda f: json.load(open(os.path.join(DATI, f), encoding='utf-8'))  # noqa: E731
        self.nomi = j('nomi_oggetti.json')
        self.pers = {p['id']: p for p in j('personaggi.json')}
        self.album = {a['id']: a for a in j('album.json')}
        self.luoghi = j('luoghi.json')
        inc = j('incantesimi.json')['incantesimi']
        per_en = {s['nome_en']: s['nome'] for s in inc}
        js = open(os.path.join(WEB, 'assets', 'incantesimi.js'), encoding='utf-8').read()
        m = re.search(r'var ORDINE_LIBRO = \{(.*?)\};', js, re.S)
        self.spell = {}
        for c, lista in re.findall(r'(\d): \[(.*?)\]', m.group(1)):
            for i, nm in enumerate(re.findall(r"'([^']*)'", lista)):
                en = {'Magic Lock': 'Lock', 'Mass Invisibility': 'Mass Invis'}.get(nm, nm)
                self.spell[(int(c) - 1) * 16 + i] = (int(c), per_en.get(nm) or per_en.get(en) or nm)
        cat = j('catalogo.json')
        self.passi = {'%s/%s' % (q['id'], p['id']) for q in cat['quest'] for p in q.get('passi', [])}
        self.quest = {q['id'] for q in cat['quest']}
        self._po = None
        self._menu = {}

    def nome(self, obj, q=0, plurale=False):
        if obj == INCANTESIMO and q in self.spell:
            c, nm = self.spell[q]
            return 'incantesimo «%s» (%d° cerchio)' % (nm, c)
        n = self.nomi.get(str(obj))
        return (n[1] if plurale else n[0]) if n else 'oggetto %d' % obj

    def menu_it(self, dialogo, en):
        """La voce di menu tradotta: le tabelle del dialogo («dialogo|tabella») o un menu numerato del testo, la stessa
        riga nel msgstr. None se non si trova."""
        if not en:
            return None
        if dialogo not in self._menu:
            if self._po is None:
                self._po = u6po.read(PO)
            tab, num = {}, {}
            for (ctxt, msgid), e in self._po.items():
                if ctxt == dialogo + '|tabella':
                    tab[msgid] = e.msgstr
                elif ctxt == dialogo and e.msgstr:
                    a = dict((int(n), t.strip()) for n, t in re.findall(r'(?:^|\n)\s*\(?(\d+)[.)]\s*([^\n]+)', msgid))
                    b = dict((int(n), t.strip()) for n, t in re.findall(r'(?:^|\n)\s*\(?(\d+)[.)]\s*([^\n]+)', e.msgstr))
                    for n, t in a.items():
                        if n in b:
                            num.setdefault(t.strip('"'), b[n].strip('"'))
            self._menu[dialogo] = (tab, num)
        tab, num = self._menu[dialogo]
        return tab.get(en) or num.get(en)

    def citta(self, npc, banco):
        """(citta', luogo, nota da rivedere) dall'album (genera_album.py: la zona del cronista); «Taglialegna (Yew)»
        diventa Yew col luogo «Taglialegna»; fuori dalle zone, i «dintorni» dell'album (da rivedere a mano)."""
        a = self.album.get(npc, {})
        c = a.get('citta')
        if c:
            m = re.match(r'^(.*) \((.*)\)$', c)
            return (m.group(2), m.group(1), None) if m else (c, None, None)
        if a.get('dintorni'):
            return a['dintorni'], None, 'fuori citta\', dintorni di %s (album): da rivedere' % a['dintorni']
        p = banco[0] if banco else self.pers.get(npc)
        if not p:
            return None, None, None
        best = min(self.luoghi, key=lambda l: (l['x'] - p['x']) ** 2 + (l['y'] - p['y']) ** 2 + (0 if l['z'] == p['z'] else 1e9))
        d = ((best['x'] - p['x']) ** 2 + (best['y'] - p['y']) ** 2) ** 0.5
        return best['nome'], None, 'il luogo piu\' vicino, a %d caselle (da rivedere)' % d


# l'agenda: la regola del gioco, col giorno della settimana, come U6.Agenda (assets/comune.js)

def agenda_voce(agenda, ora, giorno):
    voci = [v for _, v in sorted(enumerate(agenda), key=lambda iv: (iv[1][0], iv[0]))]
    if not voci:
        return None
    g, h = giorno, ora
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


def aperto(voce, regola, lavori, vietati):
    if voce is None:
        return False
    lav = voce[2]
    if regola == 'lavora':
        return lav in lavori
    if regola == 'non_durante':
        return lav != DORME and lav not in vietati
    return lav != DORME


def fasce(agenda, regola, lavori, vietati):
    """Le ore al banco: per ogni ora della settimana la voce dell'agenda, aperta o no, poi le ore
    di fila aperte nello stesso posto diventano una fascia. Senza voci legate a un giorno, le fasce di un giorno."""
    con_giorno = any(v[1] for v in agenda)
    giorni = range(1, 8) if con_giorno else [1]
    ore = []
    for g in giorni:
        for h in range(24):
            v = agenda_voce(agenda, h, g)
            ore.append((g, h, v if aperto(v, regola, lavori, vietati) else None))
    n = len(ore)
    if not any(o[2] for o in ore):
        return []
    pos = lambda o: (o[2][3], o[2][4], o[2][5]) if o[2] else None  # noqa: E731
    # si parte da un'ora chiusa (o con un cambio di posto), cosi' le fasce che passano la mezzanotte restano intere
    inizio = next((i for i in range(n) if pos(ore[i]) != pos(ore[i - 1])), 0)
    out = []
    cur = None
    for k in range(n):
        o = ore[(inizio + k) % n]
        p = pos(o)
        if p is None:
            cur = None
            continue
        if cur is not None and cur['_pos'] == p:
            cur['_fine'] = o
            if o[2][2] not in cur['lavoro']:
                cur['lavoro'].append(o[2][2])
            continue
        cur = dict(_pos=p, _inizio=o, _fine=o, lavoro=[o[2][2]])
        out.append(cur)
    res = []
    for c in out:
        (g1, h1, _), (g2, h2, _) = c['_inizio'], c['_fine']
        f = dict(da=h1, a=(h2 + 1) % 24, lavoro=c['lavoro'], x=c['_pos'][0], y=c['_pos'][1], z=c['_pos'][2])
        if len(giorni) > 1:
            # il giorno in cui finisce: l'ora dopo l'ultima aperta (a mezzanotte e' gia' il giorno dopo)
            g2b = g2 if h2 < 23 else (g2 % 7) + 1
            f['giorno'] = g1
            if g2b != g1 and not (f['a'] == 0 and (g1 % 7) + 1 == g2b and h1 > 0):
                f['giorno_a'] = g2b
        res.append(f)
    if len(giorni) > 1:
        # le fasce uguali in piu' giorni (stesse ore, stesso posto, senza passare al giorno dopo) diventano una sola,
        # coi giorni in «giorni»: Thindle apre alle 8 ogni giorno, e il 7º chiude un'ora prima
        gruppi = {}
        for f in res:
            if 'giorno_a' in f:
                continue
            k = (f['da'], f['a'], f['x'], f['y'], f['z'], tuple(f['lavoro']))
            gruppi.setdefault(k, []).append(f)
        uniti = []
        for f in res:
            if 'giorno_a' in f:
                uniti.append(f)
                continue
            k = (f['da'], f['a'], f['x'], f['y'], f['z'], tuple(f['lavoro']))
            g = gruppi.pop(k, None)
            if g is None:
                continue
            u = {k2: v for k2, v in f.items() if k2 != 'giorno'}
            u['giorni'] = sorted(x['giorno'] for x in g)
            uniti.append(u)
        res = uniti
    res.sort(key=lambda f: (f.get('giorno', (f.get('giorni') or [0])[0]), f['da']))
    return res


# --- le insegne --------------------------------------------------------------------------------------------------

INSEGNE = {
    # le descrizioni vanno nel suggerimento del cartiglio a ogni livello, anche sui «???»: niente nomi ne' voci di
    # spoiler (Gherick, la navicella di Michelle: collaudo della F6.6)
    'armaiolo': {'nome': 'Armaiolo', 'obj': 43, 'descrizione': 'armi e armature; le ricomprano a metà prezzo o meno'},
    'arcaio': {'nome': 'Archi e frecce', 'obj': 41, 'descrizione': 'archi, balestre, frecce e dardi'},
    'taverna': {'nome': 'Taverna', 'obj': 117, 'descrizione': 'birra, idromele, vino, razioni e un piatto della casa'},
    'vinaio': {'nome': 'Vinaio', 'obj': 115, 'descrizione': 'vini, anche della casa'},
    'locanda': {'nome': 'Locanda', 'obj': 163, 'descrizione': 'un letto per la notte, a persona'},
    'guaritore': {'nome': 'Guaritore', 'obj': 74, 'descrizione': 'cure, antidoti e resurrezione'},
    'mago': {'nome': 'Magia', 'obj': 57, 'descrizione': 'incantesimi, reagenti, libri di magia'},
    'emporio': {'nome': 'Emporio', 'obj': 90, 'descrizione': 'torce, olio, borse, pale e altre provviste'},
    'viveri': {'nome': 'Viveri', 'obj': 128, 'descrizione': 'pane, carne, latte, formaggio, farina, grano, miele'},
    'tessitore': {'nome': 'Lana, filo e stoffe', 'obj': 185, 'descrizione': 'lana, filo e stoffa; comprano anche la materia prima'},
    'sarto': {'nome': 'Sartoria', 'obj': 124, 'descrizione': 'vestiti'},
    'strumenti': {'nome': 'Strumenti e oggetti', 'obj': 154, 'descrizione': 'sestanti, telescopi, sfere di cristallo, vetri e specchi'},
    'legname': {'nome': 'Legname', 'obj': 274, 'descrizione': 'tronchi e assi di tasso'},
    'maniscalco': {'nome': 'Maniscalco', 'obj': 202, 'descrizione': 'ferri di cavallo'},
    'stalla': {'nome': 'Stalla', 'obj': 430, 'descrizione': 'cavalli'},
    'cantiere': {'nome': 'Maestro d\'ascia', 'obj': 149, 'descrizione': 'navi e scialuppe, con l\'atto di proprietà'},
    'cestaio': {'nome': 'Cestaia', 'obj': 191, 'descrizione': 'cesti e alveari'},
    'becchino': {'nome': 'Becchino', 'obj': 170, 'descrizione': 'cremazione'},
    'zecca': {'nome': 'Zecca', 'obj': 89, 'descrizione': 'compra l\'oro grezzo'},
    'indovino': {'nome': 'Indovino', 'obj': 155, 'descrizione': 'carte, aura, sfera: per qualche moneta'},
    'notizie': {'nome': 'Notizie', 'obj': 152, 'descrizione': 'si paga per sapere qualcosa'},
    'offerte': {'nome': 'Offerte', 'obj': 88, 'descrizione': 'si dà quanto si vuole'},
    'altro': {'nome': 'Altro', 'obj': 88, 'descrizione': 'scambi di oro fuori dalle botteghe'},
}


def insegna_automatica(voci):
    """L'insegna dalle merci (le correzioni la cambiano dove serve)."""
    objs = [v.get('obj') for v in voci if v['tipo'] in ('vende', 'atto', 'lavorazione') and v.get('obj') is not None]
    comprati = [v['porta'][0]['obj'] for v in voci if v['tipo'] == 'compra' and v.get('porta')]
    serv = {v.get('servizio') for v in voci}
    if 89 in comprati and not objs:
        return 'zecca'
    if set(objs) & {274, 277}:
        return 'legname'
    if 202 in objs:
        return 'maniscalco'
    if 170 in objs:
        return 'becchino'
    if set(objs) & {191, 422}:
        return 'cestaio'
    if set(objs) & {93, 154, 155, 118, 123}:
        return 'strumenti'
    if serv & {'cura', 'resurrezione'}:
        return 'guaritore'
    if 'letto' in serv:
        return 'locanda'
    if 'cavallo' in serv:
        return 'stalla'
    if 149 in objs:
        return 'cantiere'
    if INCANTESIMO in objs or sum(1 for o in objs if 65 <= o <= 72) >= 3:
        return 'mago'
    if set(objs) & {115, 116, 117} and set(objs) - {115}:
        return 'taverna'
    if objs and set(objs) == {115}:
        return 'vinaio'
    armi = [o for o in objs if 1 <= o <= 57 or o in (219,)]
    if armi:
        return 'arcaio' if set(armi) <= {33, 41, 42, 54, 55, 56, 50, 51} else 'armaiolo'
    if set(objs) & {185, 225, 190, 226}:
        return 'tessitore'
    if set(objs) & {137, 124, 138, 139}:
        return 'sarto'
    if set(objs) & {128, 129, 131, 132, 133, 209, 210, 180, 166, 167, 184, 265, 95}:
        return 'viveri'
    if any(v['tipo'] in ('consulto', 'offerta') for v in voci):
        return 'notizie'
    return 'altro' if not objs else 'emporio'


# --- dalla riduzione alla voce del file ----------------------------------------------------------------------------

def fonte_righe(listato, righe):
    righe = sorted(set(righe))
    if not righe:
        return listato
    parti = []
    for r in righe:
        if parti and r == parti[-1][1] + 1:
            parti[-1][1] = r
        else:
            parti.append([r, r])
    return '%s:%s' % (listato, ','.join('%d' % a if a == b else '%d-%d' % (a, b) for a, b in parti[:4]))


PORTATE = (0, 1, 2, 3, 4, 5, 6, 8, 10, 15)        # portata libera in decimi di pietra (il valore di CANCARRY)


def prezzi_col_peso(path, npc, v):
    """Per una voce il cui prezzo dipende dalla portata: rifa' la conversazione d'esempio coi pesi veri
    (ul6/TILEFLAG, regole di Nuvie: CANCARRY = (portata massima - peso portato) x 10, WEIGHT con oro e reagenti a un
    decimo; core/converse_interpret.cpp:969-983) per alcune portate libere di chi vende, e restituisce
    [[portata libera in pietre, prezzo]] (prezzo 0: rifiuta)."""
    lst = ui.Listato(path)
    out = []
    for port in PORTATE:
        oggetti = [(1, o, q, 1) for o, q in v['porta']] if v['porta'] else []
        m = ui.Mondo(npc=npc, compagnia=(1, 2), oro=0 if v['tipo'] == 'compra' else 5000, oggetti=oggetti,
                     scorta=ui.scorta_png(npc), portata={1: port, 2: port}, lavoro=(v.get('lavori') or [144])[0] or 144)
        voci, _, _ = ui.conversa(lst, m, v['esempio'])
        oro = sum(e[1][5] for e in voci if e[0] == 'evento' and e[1][0] == 'new' and e[1][3] == ORO and e[1][2] in (1, 2))
        if v['tipo'] != 'compra':
            oro = sum(e[1][5] for e in voci if e[0] == 'evento' and e[1][0] == 'del' and e[1][3] == ORO and e[1][2] in (1, 2))
        out.append([port / 10, oro])
    return out


def gratis_sotto(path, npc, v, karma):
    """Le cure gratis dei guaritori (A026_Tiberius.u6s:190-217 e :313-340; cosi' Tara, Tobatha, Sasha, Stephanie): il
    dialogo conta le monete di chi si cura (3 VAR), non quelle della compagnia, e se sono meno del prezzo va al ramo
    gratis, sia rispondendo si' sia no; li' decide il karma. I mondi senza monete non bastano a dirlo (collaudo della
    F6.6: l'Avatar con 29 monete curato gratis da Tiberius). Rifa' la conversazione d'esempio della voce a pagamento,
    col karma dato e tutti feriti e avvelenati, in quattro mondi, e vero se tornano tutti e quattro:
      chi si cura (l'Avatar) con prezzo - 1 monete, Dupre con 5000          -> curato gratis
      lo stesso, rispondendo di no all'offerta                             -> curato gratis
      l'Avatar col prezzo giusto, Dupre senza monete                       -> curato, e paga il prezzo
      si cura Dupre, con prezzo - 1 monete; l'Avatar ne ha 5000            -> Dupre curato gratis"""
    prezzo = v.get('prezzo')
    es = list(v.get('esempio') or [])
    serv = v['servizi'][0] if v.get('servizi') else None
    # nell'esempio («heal», «1», «y»): il numero sceglie chi si cura, l'ultimo si' risponde all'offerta
    i_chi = next((i for i, x in enumerate(es) if x.isdigit()), None)
    i_si = next((i for i in range(len(es) - 1, -1, -1) if es[i] in ('y', 's')), None)
    if not prezzo or serv not in ('heal', 'cure') or i_chi is None or i_si is None:
        return False
    lst = ui.Listato(path)
    lavoro = (v.get('lavori') or [144])[0] or 144

    def prova(oro, risposte, chi):
        m = ui.Mondo(npc=npc, compagnia=(1, 2), oro=oro, karma=karma, scorta=ui.scorta_png(npc), lavoro=lavoro)
        # ogni RAND al minimo: Tobatha fa ripetere a caso («Eh? Speak up!», A081_Tobatha.u6s:32-35), al minimo sente
        voci, _, _ = ui.conversa(lst, m, risposte, caso='min')
        ev = [e[1] for e in voci if e[0] == 'evento']
        servito = any(e[0] == serv and e[2] == chi for e in ev)
        pagato = sum(min(e[5], e[6]) for e in ev if e[0] == 'del' and e[3] == ORO)
        return servito, pagato

    no = list(es)
    no[i_si] = 'n'
    dupre = list(es)
    dupre[i_chi] = '2'
    return (prova({1: prezzo - 1, 2: 5000}, es, 1) == (True, 0)
            and prova({1: prezzo - 1, 2: 5000}, no, 1) == (True, 0)
            and prova({1: prezzo, 2: 0}, es, 1) == (True, prezzo)
            and prova({1: 5000, 2: prezzo - 1}, dupre, 2) == (True, 0))


def voce_finale(v, ctx, dialogo, listato):
    x = {'tipo': v['tipo']}
    tipo = v['tipo']
    if v['merce']:
        o, q = v['merce'][0]
        x['obj'] = o
        if o in (INCANTESIMO, 149, 151) or q:
            x['qual'] = q
        x['nome'] = ctx.nome(o, q)
    if tipo == 'atto' and v['merce']:
        o, q = v['merce'][0]
        scorta = [t for t in ui.scorta_png(ctx.npc_corrente) if t[0] == o and (o != 149 or (t[1] >= 128) == (q >= 128))]
        x['scorta'] = sum(t[2] for t in scorta)
        if o == 149:
            # gli atti delle navi: qualita' sotto 128 una nave, da 128 una scialuppa (la scorta dei maestri d'ascia:
            # due e due, ul6/SAVEGAME); il dialogo li sceglie con la tabella delle qualita' (A053_Peer.u6s:42-80)
            x['nome'] = 'atto di proprietà di una scialuppa' if q >= 128 else 'atto di proprietà di una nave'
    if v['porta']:
        x['porta'] = []
        qq = 1 if v.get('al_pezzo') else (v.get('porta_qta') or [1])[0]
        for o, q in v['porta']:
            d = {'obj': o, 'qta': qq, 'nome': ctx.nome(o, q)}
            if q:
                d['qual'] = q
            x['porta'].append(d)
        if 'nome' not in x:
            x['nome'] = x['porta'][0]['nome']
    if v['servizi']:
        x['servizio'] = SERVIZI.get(v['servizi'][0], v['servizi'][0])
    menu = ctx.menu_it(dialogo, v.get('menu_en'))
    # la voce del menu solo se dice qualcosa in piu' del nome (non «la birra» per la birra, non «Luce» per l'incantesimo)
    nudo = re.sub(r"^(il|lo|la|i|gli|le|un|uno|una|l')\s*", '', (menu or '').strip().lower())
    plurale = ctx.nome(x['obj'], x.get('qual', 0), plurale=True).lower() if x.get('obj') is not None else ''
    if menu and (not x.get('nome') or (nudo not in x['nome'].lower() and nudo != plurale)):
        x['menu'] = menu
    if v.get('offerta'):
        tipo = x['tipo'] = 'offerta'
    for k in ('prezzo', 'prezzi', 'per', 'al_pezzo', 'per_persona', 'colletta', 'paga'):
        if k in v:
            x[k] = v[k]
    if v.get('contrattazione'):
        x['contrattazione'] = True
    if 'prezzo_con_bit' in v:
        x['prezzo_soci'] = v['prezzo_con_bit']
        x['condizione'] = 'con un bit del personaggio acceso (da scrivere: correzioni)'
    if v.get('_una_volta'):
        x['una_volta'] = True
    if v.get('_impresa'):
        x['condizione'] = 'solo dopo un\'impresa (un bit di un altro personaggio: da scrivere nelle correzioni)'
    if x.get('servizio') == 'resurrezione':
        x['condizione'] = 'serve il corpo del compagno caduto, portato da un membro della compagnia'
    elif v.get('_con_oggetto') and x.get('obj') == INCANTESIMO:
        x['condizione'] = 'serve un libro di magia nella compagnia: l\'incantesimo si scrive nel libro di chi lo porta'
    elif v.get('_con_oggetto') and tipo not in ('servizio',):
        x['condizione'] = 'solo con un oggetto nella compagnia (da scrivere nelle correzioni)'
    if v.get('_gratis'):
        g = v['_gratis']
        ks = g.get('_karma_gratis') or []
        k = min(ks) if ks and g.get('_karma_basso_no') else None
        if gratis_sotto(os.path.join(RADICE, listato), ctx.npc_corrente, v, k if k is not None else 99):
            x['gratis_se'] = {'sotto': v['prezzo']}
            testo = ('gratis se chi si cura ha addosso meno di %d monete (le sue, non quelle della compagnia)'
                     % v['prezzo'])
            if k is not None:
                x['gratis_se']['karma_min'] = k
                testo += ', col karma almeno %d' % k
            x['gratis_se']['testo'] = testo
        else:
            if k is not None:
                x['gratis_se'] = {'oro': 0, 'karma_min': k,
                                  'testo': 'gratis a chi non ha monete, se il karma è almeno %d' % k}
            else:
                x['gratis_se'] = {'oro': 0, 'testo': 'gratis a chi non ha monete'}
            x['da_rivedere'] = ('cure gratis: la prova sotto il prezzo (gratis_sotto) non torna: rileggere il listato '
                                'e scrivere una correzione')
        x['_righe_gratis'] = g['righe']
    if v.get('_omaggio'):
        x['_omaggio'] = v['_omaggio']
    if 'prezzo' not in x and 'prezzi' not in x and tipo != 'offerta':
        x['da_rivedere'] = 'prezzi diversi: %s' % v['prezzi_visti'][:8]
    if v.get('_peso'):
        x['peso'] = prezzi_col_peso(os.path.join(RADICE, listato), ctx.npc_corrente, v)
    x['fonte'] = fonte_righe(listato, v['righe'])
    x['_righe'] = v['righe']
    x['_menu_en'] = v.get('menu_en')
    x['_testo'] = v.get('testo')
    x['_esempio'] = v.get('esempio')
    x['_lavori'] = v.get('lavori')
    return x


ORDINE_TIPI = ['vende', 'atto', 'lavorazione', 'servizio', 'compra', 'consulto', 'offerta', 'gioco', 'paga', 'furto',
               'baratto', 'scambio_oro']


def bottega(npc, nome_en, wc, trans, info, path, ctx):
    dialogo = os.path.basename(path)[:-4]
    listato = rel(path)
    ridotte = riduci(trans)
    ctx.npc_corrente = npc
    voci = [voce_finale(v, ctx, dialogo, listato) for v in ridotte]
    lav = set()
    for v in ridotte:
        if v['tipo'] != 'gratis':
            lav |= set(v['lavori'])
    regola, lavori, vietati = 'sveglio', [], []
    if wc:
        ok = lav - {0}
        if 0 not in lav and ok:
            regola, lavori = 'lavora', sorted(ok)
        else:
            vietati = sorted(set(wc) - lav)
            if vietati:
                regola = 'non_durante'
    p = ctx.pers.get(npc, {})
    ag = p.get('agenda', [])
    b = dict(png=npc, nome=p.get('nome') or ctx.album.get(npc, {}).get('nome') or nome_en, dialogo=dialogo,
             listato=listato, impronta=impronta_file(path), mod=path.startswith(MOD))
    banco = fasce(ag, regola, set(lavori), set(vietati))
    citta, luogo, nota_citta = ctx.citta(npc, banco)
    b['citta'] = citta
    if luogo:
        b['luogo'] = luogo
    if nota_citta:
        b['_citta_da_rivedere'] = nota_citta
    b['insegna'] = insegna_automatica(voci)
    b['regola'] = regola
    if lavori:
        b['lavori'] = lavori
    if vietati:
        b['lavori_vietati'] = vietati
    b['banco'] = banco
    voci.sort(key=lambda v: (ORDINE_TIPI.index(v['tipo']) if v['tipo'] in ORDINE_TIPI else 99, min(v['_righe'] or [0]),
                             v.get('prezzo') or 0))
    b['voci'] = voci
    b['_esplorazione'] = info
    return b


# --- le correzioni a mano ------------------------------------------------------------------------------------------

def leggi_correzioni(path=CORREZIONI):
    if not os.path.exists(path):
        return {'versione': 1, 'botteghe': {}}
    return json.load(open(path, encoding='utf-8'))


def testo_fonte(fonte):
    """Il testo delle righe citate da una fonte «percorso:righe» (righe: 12 / 12-15 / 12,14); None se non si legge."""
    out = []
    for parte in re.split(r';\s*', fonte or ''):
        m = re.match(r'\s*((?:mod|src)/converse/[^:]+\.u6s):([\d,\- ]+)', parte)
        if not m:
            continue
        p = os.path.join(RADICE, m.group(1))
        if not os.path.exists(p):
            return None
        righe = righe_di(p)
        for pezzo in m.group(2).split(','):
            pezzo = pezzo.strip()
            if not pezzo:
                continue
            a, _, b = pezzo.partition('-')
            a, b = int(a), int(b or a)
            out.extend(r.strip() for r in righe[a - 1:b])
    return '\n'.join(out) if out else None


def impronta_fonte(fonte):
    t = testo_fonte(fonte)
    return sha(t) if t is not None else None


def corrisponde(v, trova):
    for k, val in trova.items():
        if k == 'riga':
            if val not in v.get('_righe', []):
                return False
        elif k == 'menu_en':
            if v.get('_menu_en') != val:
                return False
        elif k == 'servizio':
            if v.get('servizio') != val:
                return False
        elif k == 'cerchio':
            if v.get('obj') != INCANTESIMO or (v.get('qual', 0) // 16 + 1) != val:
                return False
        elif k == 'porta':
            if not v.get('porta') or v['porta'][0]['obj'] != val:
                return False
        elif v.get(k) != val:
            return False
    return True


def applica_correzioni(botteghe, corr, ctx, errori):
    per_dialogo = {b['dialogo']: b for b in botteghe}
    for dialogo, c in corr.get('botteghe', {}).items():
        b = per_dialogo.get(dialogo)
        if b is None:
            errori.append('correzioni: %s non e\' fra le botteghe (non muove piu\' oro?)' % dialogo)
            continue
        for k, val in (c.get('bottega') or {}).items():
            if k in ('fonte', 'impronta', 'perche'):
                continue
            if val is None:
                b.pop(k, None)
            else:
                b[k] = val
        if 'citta' in (c.get('bottega') or {}):
            b.pop('_citta_da_rivedere', None)
        for i, op in enumerate(c.get('voci', [])):
            dove = '%s, voce %d' % (dialogo, i + 1)
            if 'aggiungi' in op:
                nv = dict(op['aggiungi'])
                nv['mano'] = True
                nv.setdefault('fonte', op.get('fonte'))
                nv['_righe'] = []
                b['voci'].append(nv)
                continue
            trova = op.get('trova') or {}
            trovate = [v for v in b['voci'] if corrisponde(v, trova)]
            if not trovate:
                errori.append('correzioni: %s: nessuna voce con %s' % (dove, json.dumps(trova, ensure_ascii=False)))
                continue
            if op.get('tutte') is not True and len(trovate) > 1:
                errori.append('correzioni: %s: %d voci con %s (aggiungi "tutte": true se e\' voluto)'
                              % (dove, len(trovate), json.dumps(trova, ensure_ascii=False)))
                continue
            if 'togli' in op or op.get('azione') == 'togli':
                for v in trovate:
                    b['voci'].remove(v)
                continue
            for v in trovate:
                for k, val in (op.get('imposta') or {}).items():
                    if val is None:
                        v.pop(k, None)
                    else:
                        v[k] = val
                if op.get('fonte') and 'fonte' not in (op.get('imposta') or {}):
                    v['fonte'] = op['fonte']
                v['mano'] = True
                v.pop('da_rivedere', None)
        for k in ('note',):
            if k in c:
                # l'impronta serve a --controlla, non alle pagine
                b[k] = [{kk: vv for kk, vv in n.items() if kk != 'impronta'} for n in c[k]]


def controlla_passi(dati, ctx, errori):
    """Ogni «missione» e «scopre» citato deve esistere nel catalogo."""
    for b in dati['botteghe']:
        for v in b['voci']:
            for k in ('missione', 'scopre', 'scopre_soci'):
                if k in v and v[k] not in ctx.passi and v[k] not in ctx.quest:
                    errori.append('%s: %s «%s» non e\' un passo del catalogo' % (b['dialogo'], k, v[k]))
    for a in dati.get('assenti') or []:
        if 'scopre' in a and a['scopre'] not in ctx.passi and a['scopre'] not in ctx.quest:
            errori.append('che cosa non c\'e\' («%s»): scopre «%s» non e\' un passo del catalogo' % (a.get('cosa'), a['scopre']))
        if a.get('spoiler', 2) not in (0, 1, 2):
            errori.append('che cosa non c\'e\' («%s»): spoiler %r non e\' 0, 1 o 2' % (a.get('cosa'), a.get('spoiler')))


# --- i giri di denaro ------------------------------------------------------------------------------------------------

def giri(botteghe):
    """Si compra da uno e si rivende a un altro per di piu', al pezzo (D39; botteghe.md §7.1): per ogni oggetto, chi lo
    vende al prezzo piu' basso e chi lo ricompra per di piu'. Calcolati dai listini (le voci con spoiler 2 escluse)."""
    vende = defaultdict(list)
    compra = defaultdict(list)
    for b in botteghe:
        for v in b['voci']:
            if v.get('spoiler', 0) >= 2 or 'prezzo' not in v:
                continue
            if v['tipo'] == 'vende' and v.get('obj') is not None:
                vende[v['obj']].append((Fraction(v['prezzo'], v.get('per') or 1), b, v))
            elif v['tipo'] == 'compra' and v.get('porta'):
                compra[v['porta'][0]['obj']].append((Fraction(v['prezzo'], v.get('per') or 1), b, v))
    num = lambda f: int(f) if f.denominator == 1 else float(f)  # noqa: E731
    out = []
    for o in sorted(set(vende) & set(compra)):
        pmin = min(t[0] for t in vende[o])
        pmax = max(t[0] for t in compra[o])
        if pmax <= pmin:
            continue
        chi_vende = [t for t in sorted(vende[o], key=lambda t: (t[0], t[1]['png'])) if t[0] < pmax]
        chi_compra = [t for t in sorted(compra[o], key=lambda t: (-t[0], t[1]['png'])) if t[0] > pmin]
        voce = lambda t: {'png': t[1]['png'], 'nome': t[1]['nome'], 'citta': t[1]['citta'], 'prezzo': num(t[0]),  # noqa: E731
                          'fonte': t[2]['fonte']}
        stessa = any(a[1]['citta'] == c[1]['citta'] and c[0] > a[0] for a in chi_vende for c in chi_compra)
        out.append({'id': 'giro_%d' % o, 'obj': o, 'nome': chi_vende[0][2].get('nome'),
                    'compra': [voce(t) for t in chi_vende], 'rivende': [voce(t) for t in chi_compra],
                    'guadagno': num(pmax - pmin), 'stessa_citta': stessa, 'spoiler': 2})
    return out


# --- il file -----------------------------------------------------------------------------------------------------

def pulisci(dati):
    """Toglie i campi di lavoro (quelli che cominciano con _)."""
    def p(x):
        if isinstance(x, dict):
            return {k: p(v) for k, v in x.items() if not k.startswith('_')}
        if isinstance(x, list):
            return [p(v) for v in x]
        return x
    return p(dati)


def genera(processi=6, cache=CACHE, solo=None, errori=None):
    errori = [] if errori is None else errori
    ctx = Contorno()
    files = listati_con_oro()
    usati = dict(files)
    if solo:
        usati = {k: v for k, v in files.items() if any(s.lower() in k.lower() for s in solo)}
    t0 = time.time()
    risultati = {}
    lista = sorted(usati.items())
    if processi > 1 and len(lista) > 1:
        from multiprocessing import Pool
        with Pool(processi) as pool:
            for (k, _), r in zip(lista, pool.starmap(visita, [(p, cache) for _, p in lista])):
                risultati[k] = r
    else:
        for k, p in lista:
            risultati[k] = visita(p, cache)
    botteghe = []
    for k, path in lista:
        npc, nome_en, wc, trans, info = risultati[k]
        if npc in ESCLUSI:
            continue
        botteghe.append(bottega(npc, nome_en, wc, trans, info, path, ctx))
    botteghe.sort(key=lambda b: b['png'])
    corr = leggi_correzioni()
    applica_correzioni(botteghe, corr, ctx, errori)
    for b in botteghe:
        # una bottega le cui voci sono tutte di spoiler 1 o 2 prende il livello piu' basso (Wanda: solo con «Tutto»)
        if 'spoiler' not in b and b['voci'] and all(v.get('spoiler', 0) > 0 for v in b['voci']):
            b['spoiler'] = min(v['spoiler'] for v in b['voci'])
    dati = {
        'versione': 2,
        'fonti': {'strumento': 'mappa/strumenti/genera_botteghe.py', 'interprete': 'tools/u6interp.py',
                  'correzioni': rel(CORREZIONI), 'listati': 'mod/converse (prevale) e src/converse',
                  'ricerca': 'mappa/studio/_lavoro/f6/botteghe.md'},
        'insegne': INSEGNE,
        'botteghe': botteghe,
    }
    dati['giri'] = giri(botteghe)
    for k in ('difetti', 'assenti', 'prove'):
        if k in corr:
            dati[k] = corr[k]
    controlla_passi(dati, ctx, errori)
    dati['_secondi'] = round(time.time() - t0, 1)
    return dati


def scrivi(dati, path):
    testo = json.dumps(pulisci(dati), ensure_ascii=False, indent=1)
    with open(path + '.tmp', 'w', encoding='utf-8') as f:
        f.write(testo + '\n')
    os.replace(path + '.tmp', path)


def mostra(dati, nomi):
    for b in dati['botteghe']:
        if nomi and not any(n.lower() in (b['nome'] + ' ' + b['dialogo']).lower() for n in nomi):
            continue
        print('== %d %s (%s) %s · %s · %s %s' % (b['png'], b['nome'], b['listato'], b.get('citta'), b['insegna'],
                                                b['regola'], b.get('lavori') or b.get('lavori_vietati') or ''))
        for f in b['banco']:
            print('   banco %s%s%02d-%02d%s %s a %d,%d,%d' % ('g%d ' % f['giorno'] if 'giorno' in f else '',
                                                     'giorni %s ' % ','.join(map(str, f['giorni'])) if 'giorni' in f else '',
                                                     f['da'], f['a'], ' g%d' % f['giorno_a'] if 'giorno_a' in f else '',
                                                     f['lavoro'], f['x'], f['y'], f['z']))
        if b.get('_citta_da_rivedere'):
            print('   citta\': %s' % b['_citta_da_rivedere'])
        for v in b['voci']:
            extra = {k: v[k] for k in v if not k.startswith('_') and k not in ('tipo', 'nome', 'fonte', 'obj', 'qual')}
            print('   %-11s %-40s %s  [%s]' % (v['tipo'], (v.get('nome') or '')[:40], json.dumps(extra, ensure_ascii=False),
                                             v['fonte'].split('/')[-1]))
            if v.get('_omaggio'):
                print('               omaggio? %s' % v['_omaggio'])


def confronta(vecchio, nuovo):
    """Le differenze fra due file, per bottega e per voce."""
    out = []
    vb = {b['dialogo']: b for b in vecchio.get('botteghe', [])}
    nb = {b['dialogo']: b for b in nuovo.get('botteghe', [])}
    for d in sorted(set(vb) | set(nb)):
        if d not in nb:
            out.append('- bottega %s non c\'e\' piu\'' % d)
            continue
        if d not in vb:
            out.append('+ bottega nuova %s (%s)' % (d, nb[d]['nome']))
            continue
        a, b = vb[d], nb[d]
        for k in sorted(set(a) | set(b)):
            if k == 'voci':
                continue
            if a.get(k) != b.get(k):
                out.append('~ %s: %s %s -> %s' % (d, k, json.dumps(a.get(k), ensure_ascii=False)[:120],
                                                    json.dumps(b.get(k), ensure_ascii=False)[:120]))
        ka = [json.dumps(v, sort_keys=True, ensure_ascii=False) for v in a['voci']]
        kb = [json.dumps(v, sort_keys=True, ensure_ascii=False) for v in b['voci']]
        for x in ka:
            if x not in kb:
                out.append('- %s: %s' % (d, x[:220]))
        for x in kb:
            if x not in ka:
                out.append('+ %s: %s' % (d, x[:220]))
    for k in ('giri', 'difetti', 'assenti', 'prove', 'insegne'):
        if vecchio.get(k) != nuovo.get(k):
            out.append('~ %s cambiati' % k)
    return out


def controlla_correzioni(corr):
    """Le correzioni le cui righe citate sono cambiate (o senza impronta)."""
    out = []
    for dialogo, c in corr.get('botteghe', {}).items():
        elenco = [('bottega', c['bottega'])] if c.get('bottega') else []
        elenco += [('voce %d' % (i + 1), op) for i, op in enumerate(c.get('voci', []))]
        elenco += [('nota %d' % (i + 1), n) for i, n in enumerate(c.get('note', []))]
        oggi = 'mod/converse/' if os.path.exists(os.path.join(MOD, dialogo + '.u6s')) else 'src/converse/'
        for dove, op in elenco:
            f = op.get('fonte')
            if not f or not re.search(r'(mod|src)/converse/', f):
                continue
            for cart in re.findall(r'((?:mod|src)/converse/)%s\.u6s' % re.escape(dialogo), f):
                if cart != oggi:
                    out.append('%s, %s: la fonte cita %s%s.u6s, ma il listato di oggi e\' %s%s.u6s'
                               % (dialogo, dove, cart, dialogo, oggi, dialogo))
            imp = impronta_fonte(f)
            if imp is None:
                out.append('%s, %s: la fonte %s non si legge' % (dialogo, dove, f))
            elif not op.get('impronta'):
                out.append('%s, %s: senza impronta (lancia --impronte)' % (dialogo, dove))
            elif op['impronta'] != imp:
                out.append('%s, %s: le righe di %s sono cambiate: rileggere la correzione, poi --impronte' % (dialogo, dove, f))
    for k in ('difetti',):
        for i, d in enumerate(corr.get(k, [])):
            f = d.get('fonte')
            if f and d.get('impronta') and impronta_fonte(f) != d['impronta']:
                out.append('%s %d (%s): le righe di %s sono cambiate' % (k, i + 1, d.get('id'), f))
    return out


def scrivi_impronte(path=CORREZIONI):
    corr = leggi_correzioni(path)
    n = 0
    for dialogo, c in corr.get('botteghe', {}).items():
        elenco = ([c['bottega']] if c.get('bottega') else []) + list(c.get('voci', [])) + list(c.get('note', []))
        for op in elenco:
            f = op.get('fonte')
            if f and re.search(r'(mod|src)/converse/', f):
                imp = impronta_fonte(f)
                if imp and op.get('impronta') != imp:
                    op['impronta'] = imp
                    n += 1
    for d in corr.get('difetti', []):
        f = d.get('fonte')
        if f and re.search(r'(mod|src)/converse/', f):
            imp = impronta_fonte(f)
            if imp and d.get('impronta') != imp:
                d['impronta'] = imp
                n += 1
    with open(path + '.tmp', 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(corr, ensure_ascii=False, indent=1) + '\n')
    os.replace(path + '.tmp', path)
    return n


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--controlla', action='store_true', help='non scrive: listati cambiati, correzioni da rileggere, differenze')
    ap.add_argument('--mostra', help='il listino di alcune botteghe (nomi o pezzi di nome, separati da virgole); non scrive')
    ap.add_argument('--impronte', action='store_true', help='riscrive le impronte delle righe citate dalle correzioni')
    ap.add_argument('--uscita', default=USCITA, help='dove scrivere (di serie web/dati/botteghe.json)')
    ap.add_argument('--processi', type=int, default=min(6, os.cpu_count() or 1))
    ap.add_argument('--cache', default=CACHE)
    ap.add_argument('--senza-cache', action='store_true')
    a = ap.parse_args(argv)
    if a.impronte:
        n = scrivi_impronte()
        print('impronte riscritte: %d' % n)
        return 0
    cache = None if a.senza_cache else a.cache
    errori = []
    if a.mostra:
        dati = genera(a.processi, cache, solo=None, errori=errori)
        mostra(dati, [x.strip() for x in a.mostra.split(',') if x.strip()])
        for e in errori:
            print('ERRORE:', e)
        return 1 if errori else 0
    if a.controlla:
        esito = 0
        vecchio = json.load(open(a.uscita, encoding='utf-8')) if os.path.exists(a.uscita) else {'botteghe': []}
        files = listati_con_oro()
        imp_vecchie = {b['dialogo']: (b.get('listato'), b.get('impronta')) for b in vecchio.get('botteghe', [])}
        for d, p in sorted(files.items()):
            if d in imp_vecchie:
                l, imp = imp_vecchie[d]
                if l != rel(p):
                    print('listato cambiato di cartella: %s: %s -> %s' % (d, l, rel(p)))
                    esito = 1
                elif imp != impronta_file(p):
                    print('listato cambiato: %s (%s)' % (d, rel(p)))
                    esito = 1
            elif not any(str(n) == d for n in ESCLUSI) and ui.Listato(p).npc not in ESCLUSI:
                print('listato che ora muove oro: %s' % d)
                esito = 1
        for d in sorted(set(imp_vecchie) - set(files)):
            print('listato che non muove piu\' oro: %s' % d)
            esito = 1
        for r in controlla_correzioni(leggi_correzioni()):
            print('correzione:', r)
            esito = 1
        dati = genera(a.processi, cache, errori=errori)
        for e in errori:
            print('ERRORE:', e)
            esito = 1
        diff = confronta(vecchio, pulisci(dati))
        for r in diff:
            print(r)
        if diff:
            esito = 1
        print('controllo: %s (%d botteghe, %d voci, %.0f s)' % ('tutto torna' if not esito else 'ci sono differenze',
                                                             len(dati['botteghe']), sum(len(b['voci']) for b in dati['botteghe']),
                                                             dati['_secondi']))
        return esito
    dati = genera(a.processi, cache, errori=errori)
    if errori:
        for e in errori:
            print('ERRORE:', e)
        print('non scrivo %s' % a.uscita)
        return 2
    scrivi(dati, a.uscita)
    print('scritto %s: %d botteghe, %d voci, %d giri (%.0f s)' % (a.uscita, len(dati['botteghe']),
                                                                 sum(len(b['voci']) for b in dati['botteghe']),
                                                                 len(dati['giri']), dati['_secondi']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
