#!/usr/bin/env python3
"""F6.5: le voci del sito che dipendono dalla forma delle consegne corrette (mappa/studio/PROGETTO_F6.md par. 3.7,
punto 1, D31 a e D52 a), e le righe dei listati che citano.

Le missioni e gli indizi di Sandy (la torta), Ephemerides (la lente), Pridgarm (la chiave della cella), Homer (il
mantello di tempesta) e Morchella (il pezzo di mappa 405) sono scritti a mano in mappa/web/dati/catalogo.json e
indizi.json (mappa/LEGGIMI.md, «Rigenerare»). Le loro fonti dicevano «GIVE dal portatore», la forma dell'originale,
che nell'originale non prende l'oggetto da una borsa e da' lo stesso il premio. Nella F6.5 i cinque dialoghi prendono con
DELETE dal portatore, controllano che l'oggetto sia sparito e solo allora danno il premio: le fonti lo devono dire, con
le righe dei listati di oggi. In piu' la F6.5 sposta le righe di A075_Sandy e A035_Ephemerides (il commento in testa),
che altre voci citano per altro (Whitsaber, i pezzi 402 e 403, i traguardi «Tra gli studiosi» e «Occhi sul cielo»,
gli strumenti della missione dell'Avatar): anche quelle si riscrivono.

Il testo delle voci non cambia: nessuna diceva che l'oggetto resta nella borsa o che la resurrezione e' gratis, e i
passi valgono gia' sui bit che i listati accendono dopo la consegna riuscita. Lo controlla lo script, che si ferma se
trova nel catalogo o negli indizi una frase cosi' (FRASI_VIETATE) o se un listato non ha ancora la forma nuova.

Ogni riga citata si cerca nel listato col suo contenuto (un'ancora: Listato.trova in voci()), non col numero: se
manca, lo script si ferma e dice quale. Le voci si riscrivono per intero dal modello, quindi lo script si rilancia quante volte si vuole,
in qualunque ordine con dati_f61.py, dati_f62.py e dati_f64.py, che non toccano queste voci.

  dati_f65.py                  che cosa cambierebbe (nessuna scrittura)
  dati_f65.py --scrivi         scrive catalogo.json e indizi.json (stessa indentazione di dati_f64.py)
  dati_f65.py --web DIR        un'altra copia del sito (il banco del cronista)
  dati_f65.py --mod DIR        altri listati
"""
import argparse
import json
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
PROGETTO = os.path.abspath(os.path.join(QUI, *['..'] * 7))      # /data/claude/ultima6
SRC = os.path.join(PROGETTO, 'src', 'converse')

# frasi che non devono restare nel sito (minuscolo): la consegna che lascia l'oggetto nella borsa, la resurrezione
# gratis, il consiglio di tirare fuori l'oggetto dalla borsa
FRASI_VIETATE = (r'rest\w* nella borsa', r'lascia\w* .{0,40}nella borsa', r'tirate\w* fuori', r'tiratel\w* fuori',
                 r'resurrezione .{0,30}gratis', r'gratis.{0,40}resurre', r'resuscit\w* gratis', r'gratis.{0,40}resuscit')


class Errore(Exception):
    pass


class Listato:
    def __init__(self, nome, mod):
        p = os.path.join(mod, nome + '.u6s')
        self.mod = os.path.exists(p)
        if not self.mod:
            p = os.path.join(SRC, nome + '.u6s')
        self.nome = nome
        self.rel = ('mod/converse/' if self.mod else 'src/converse/') + nome + '.u6s'
        self.righe = open(p, encoding='utf-8').read().split('\n')

    def r(self, i):
        return self.righe[i - 1].strip()

    def trova(self, ancora, da=1, a=None, nota=''):
        """La prima riga da `da` in poi (fino ad `a`) che contiene l'ancora (una regex sul testo senza spazi in testa)."""
        a = a or len(self.righe)
        for i in range(da, a + 1):
            if re.search(ancora, self.r(i)):
                return i
        raise Errore('%s: non trovo %r dopo la riga %d%s' % (self.rel, ancora, da, (' (%s)' % nota) if nota else ''))

    def uguale(self, i, ancora):
        if not re.search(ancora, self.r(i)):
            raise Errore('%s:%d non e\' %r ma %r' % (self.rel, i, ancora, self.r(i)))
        return i


def intervallo(a, b):
    return '%d' % a if a == b else '%d-%d' % (a, b)


# ----- le cinque consegne: la forma nuova ------------------------------------------------------------------------------
def consegna(L, obj, qual, premio, da=1, oggetto=''):
    """La consegna nella forma della F6.5 (PROGETTO_F6.md par. 2.2 regola 2): DELETE dell'oggetto obj/qual dal
    portatore (0 VAR, trovato con OBJINPARTY), poi un controllo (OBJINPARTY o OBJCOUNT dopo il DELETE), e il premio
    (la riga `premio`) solo dopo. Niente GIVE dell'oggetto dal portatore. Rende (riga di OBJINPARTY, riga del DELETE,
    riga del controllo, riga del premio)."""
    o = r'd[34]:%d' % obj
    q = r'd3:%d' % qual
    cerca = L.trova(r'^ASSIGN %s %s OBJINPARTY EVAL$' % (o, q), da, nota='OBJINPARTY di %s' % oggetto)
    canc = L.trova(r'^DELETE 0 VAR EVAL %s EVAL %s EVAL' % (o, q), cerca, nota='DELETE di %s dal portatore' % oggetto)
    controllo = L.trova(r'%s %s (OBJINPARTY|OBJCOUNT)|OBJCOUNT' % (o, q), canc + 1,
                        nota='il controllo dopo il DELETE di %s' % oggetto)
    p = L.trova(premio, canc + 1, nota='il premio di %s' % oggetto)
    if p < controllo:
        raise Errore('%s: il premio (riga %d) viene prima del controllo (riga %d)' % (L.rel, p, controllo))
    for i in range(1, len(L.righe) + 1):
        if re.match(r'^GIVE %s EVAL %s EVAL 0 VAR EVAL' % (o, q), L.r(i)):
            raise Errore('%s:%d: c\'e\' ancora il GIVE di %s dal portatore' % (L.rel, i, oggetto))
    return cerca, canc, controllo, p


def forma(L, obj, canc, controllo, premio, chi, nomepremio, pron='lo'):
    """La forma della consegna detta per la fonte, con le righe: il conto prima (se c'e'), il DELETE, il controllo
    (OBJCOUNT che riconta, o OBJINPARTY che non trova piu' l'oggetto), il NEW a chi lo riceve (se c'e') e il premio.
    Rende (prima riga, testo)."""
    da = canc - 1 if re.search(r'd[34]:%d OBJCOUNT' % obj, L.r(canc - 1)) else canc
    parti = ['F6.5: '] + (['conto del portatore (OBJCOUNT) a %d, ' % da] if da < canc else [])
    parti.append('DELETE %d dal portatore a %d, ' % (obj, canc))
    parti.append(('OBJCOUNT che riconta a %d' if 'OBJCOUNT' in L.r(controllo) else
                  'OBJINPARTY che non ' + pron + ' trova piu\' a %d') % controllo)
    nuovo = next((i for i in range(controllo, premio) if re.match(r'^NEW d3:235 EVAL d[34]:%d EVAL' % obj, L.r(i))),
                 None)
    if nuovo:
        parti.append(', NEW a %s a %d' % (chi, nuovo))
    parti.append(', %s a %d' % (nomepremio, premio))
    return da, ''.join(parti)


# ----- le voci -------------------------------------------------------------------------------------------------------
def voci(mod):
    """{(file, chiave, campo): testo}. file 'catalogo' con chiave ('passo', missione, passo) o ('traguardo', id);
    file 'indizi' con chiave l'id dell'indizio."""
    S, E = Listato('A075_Sandy', mod), Listato('A035_Ephemerides', mod)
    P, H, M = Listato('A061_Pridgarm', mod), Listato('B017_Homer', mod), Listato('B057_Morchella', mod)
    for L in (S, E, P, H, M):
        if not L.mod:
            raise Errore('%s: manca in mod/converse (la consegna non e\' ancora corretta)' % L.nome)
    v = {}

    # --- Sandy: l'uovo di drago (bit 2) ---
    s_ciao = S.trova(r'^TEXT "\\"Hello there, \$G\.\\""$')
    s_l001 = S.trova(r'^L001:$')
    s_cerca, s_canc, s_contr, s_setf = consegna(S, 417, 0, r'^SETF d3:235 EVAL d3:2 EVAL$', oggetto="l'uovo di drago")
    s_four = S.trova(r'^KEYWORDS "four,said,much,alre"$')
    s_four_ok = S.trova(r'^JUMP L001$', s_four)
    s_four_fine = S.trova(r'^JUMP L003$', s_four)
    s_second = S.trova(r'Second, there is one on Dagger Isle')
    s_third = S.trova(r'Third, I know of a pirate at Empath Abbey')
    s_egg = S.trova(r'^KEYWORDS "egg"$')
    s_egg_fine = S.trova(r"It's not far", s_egg)
    s_da, forma_s = forma(S, 417, s_canc, s_contr, s_setf, 'Sandy', 'SETF 2')
    v[('catalogo', ('passo', 'torta', 'uovo'), 'fonte')] = (
        "%s:%d; mappa/web/dati/oggetti_4.json (dieci uova fra 41,41 e 46,46, livello 4)" % (S.rel, s_cerca))
    v[('catalogo', ('passo', 'torta', 'sandy'), 'fonte')] = "%s:%s (%s)" % (S.rel, intervallo(s_da, s_setf), forma_s)
    v[('indizi', 'torta/uovo', 'fonte')] = (
        "mappa/web/dati/oggetti_4.json (uova 417 fra 41,41 e 46,46, livello 4; uova di mostri con draghi e draghetti); "
        "%s:%s; mappa/web/dati/ingressi.json (destard); percorso ricalcolato su ul6/MAP; %s:%d, %s (DELETE dal "
        "portatore, F6.5: anche da una borsa); mod/converse/B054_Shubin.u6s (dal portatore, F5.7)"
        % (S.rel, intervallo(s_egg, s_egg_fine), S.rel, s_cerca, intervallo(s_da, s_setf)))
    v[('indizi', 'torta/sandy', 'fonte')] = (
        "%s:%s (%s), %s; mappa/web/dati/personaggi.json (PNG 75)"
        % (S.rel, intervallo(s_ciao, s_l001 - 1), forma_s, intervallo(s_four, s_four_fine)))
    v[('indizi', 'mappa_strappata/whitsaber', 'fonte')] = (
        "src/converse/A076_Whitsaber.u6s:55-60, 90-100 (SETF 2); %s:%s; traduzione/dialoghi.po (A076_Whitsaber, "
        "parole sand,alas,gord,prim,uffi); mappa/web/dati/personaggi.json (PNG 76)" % (S.rel, intervallo(s_four, s_four_ok)))
    v[('indizi', 'mappa_strappata/pezzo_402', 'fonte')] = (
        "src/converse/B039_Arturos.u6s:21-28, 204-267 (DELETE monete dall'Avatar, CANCARRY, GIVE 402); "
        "src/converse/B048_Sylaina.u6s:59-84; %s:%d; mappa/web/dati/personaggi.json (PNG 138)" % (S.rel, s_third))
    v[('indizi', 'mappa_strappata/pezzo_403', 'fonte')] = (
        "mappa/web/dati/oggetti_1.json (cassa 237,53,1 con la borsa e il pezzo 403); src/converse/B043_Bonn.u6s:79-90, "
        "135-143; %s:%d; mappa/web/dati/ingressi.json (isola_pugnale)" % (S.rel, s_second))

    # --- Ephemerides: la Lente gargoyle (bit 7), poi la spada di vetro e la Lente di Britannia (bit 6) ---
    e_nome = E.trova(r'^SETF d3:235 EVAL 0 EVAL$')
    e_tele = E.trova(r'^IF 32 VAR d3:138 NE EVAL$')
    e_tele_fine = E.trova(r'^BYE$', e_tele)
    e_l000 = E.trova(r'^L000:$')
    e_l000_fine = E.trova(r'^ENDIF$', e_l000)
    e_lente = E.trova(r'^KEYWORDS "vort,lens,conc"$')
    e_cerca, e_canc, e_contr, e_setf7 = consegna(E, 396, 0, r'^SETF d3:235 EVAL d3:7 EVAL$', e_lente, 'la lente')
    E.trova(r'^NEW d3:235 EVAL d4:396 EVAL', e_canc, e_setf7, nota='NEW della lente a Ephemerides: a L003 la rida\'')
    e_tasca = E.trova(r'he pockets the lens', e_setf7)
    e_spada = E.uguale(E.trova(r'When you bring me a glass @sword', e_lente), r'^TEXT ')
    E.uguale(e_spada - 1, r'^IF 0 VAR d4:32769 EQ EVAL$')
    E.uguale(e_spada + 1, r'^JUMP L002$')
    e_swor = E.trova(r'^KEYWORDS "swor"$')
    e_swor_if = E.uguale(e_swor + 2, r'^IF d3:48 d3:0 OBJINPARTY')
    e_swor_fine = E.trova(r'^ENDIF$', e_swor)
    e_l003 = E.trova(r'^L003:$')
    e_setf6 = E.trova(r'^SETF d3:235 EVAL d3:6 EVAL$', e_l003)
    e_give = E.trova(r'^GIVE d4:396 EVAL d3:0 EVAL d3:235 EVAL d3:1 EVAL$', e_l003)
    e_new394 = E.trova(r'^NEW d3:1 EVAL d4:394 EVAL', e_l003)
    e_compra = E.trova(r'^NEW 3 VAR EVAL d2@L009')
    e_da, forma_e = forma(E, 396, e_canc, e_contr, e_setf7, 'Ephemerides', 'SETF 7')
    v[('catalogo', ('passo', 'lenti', 'ephemerides'), 'fonte')] = (
        "%s:%s (%s)" % (E.rel, intervallo(e_da, e_setf7), forma_e))
    v[('catalogo', ('passo', 'lenti', 'spada'), 'fonte')] = (
        "%s:%d, %d; src/converse/A070_Dale.u6s:115" % (E.rel, e_setf7, e_swor_if))
    v[('catalogo', ('passo', 'lenti', 'lente_britannia'), 'fonte')] = "%s:%s" % (E.rel, intervallo(e_setf6, e_new394))
    v[('catalogo', ('passo', 'missione_avatar', 'strumenti'), 'fonte')] = (
        "mappa/web/dati/oggetti_4.json (Cubo a 147,57,4); src/converse/B071_Lensmaker.u6s:125; %s:%s"
        % (E.rel, intervallo(e_give, e_new394)))
    v[('catalogo', ('traguardo', 'studiosi_lycaeum'), 'fonte')] = (
        "src/converse/A033_Mariah.u6s:15; A034_Thariand.u6s:12; %s:%d; src/converse/A036_Xiao.u6s:25; "
        "A037_Dargoth.u6s:42" % (E.rel, e_nome))
    v[('catalogo', ('traguardo', 'occhi_sul_cielo'), 'fonte')] = "%s:%d" % (E.rel, e_compra)
    v[('indizi', 'missione_avatar/strumenti', 'fonte')] = (
        "mappa/web/dati/oggetti_4.json (Cubo a 147,57,4); src/converse/B044_Papa.u6s:111-130; mappa/web/dati/"
        "oggetti_5.json (lente rotta a 124,194,5); src/converse/B071_Lensmaker.u6s:109-125; %s:%s; mappa/web/dati/"
        "personaggi.json (Ephemerides verso 955,404 dalle 15 alle 21)" % (E.rel, intervallo(e_spada, e_new394)))
    v[('indizi', 'lenti/ephemerides', 'fonte')] = (
        "%s:%s (al telescopio, tipo di lavoro 138), %s (%s); src/converse/A070_Dale.u6s:45-49 (un fabbricante di "
        "lenti vicino al Lycaeum); mod/converse/B069_Naxatilor.u6s:126-132, 198-200; mappa/web/dati/personaggi.json "
        "(PNG 35)" % (E.rel, intervallo(e_tele, e_tele_fine), intervallo(e_lente, e_tasca), forma_e))
    v[('indizi', 'lenti/spada', 'fonte')] = (
        "src/converse/A070_Dale.u6s:27-43, 59-72, 82-116 (DELETE 5 gemme, NEW 48); %s:%s, %s; "
        "src/converse/B016_Budo.u6s:103-105; mappa/web/dati/oggetti_*.json (altre spade di vetro); "
        "mappa/web/dati/personaggi.json (PNG 70)"
        % (E.rel, intervallo(e_spada - 1, e_spada + 1), intervallo(e_swor, e_swor_fine)))
    v[('indizi', 'lenti/lente_britannia', 'fonte')] = (
        "%s:%s, %s (SETF 6, GIVE 396, NEW 394); mappa/web/dati/personaggi.json (PNG 35)"
        % (E.rel, intervallo(e_l000, e_l000_fine), intervallo(e_l003, e_new394)))

    # --- Pridgarm: la chiave della cella restituita (64/11; bit 2 spento, +7 di karma) ---
    p_bit2 = P.trova(r'^IF d3:235 d3:2 FLAG d3:0 EQ EVAL$')
    p_cerca, p_canc, p_contr, p_karma = consegna(P, 64, 11, r'^ADDKARMA d3:7 EVAL$', p_bit2, 'la chiave della cella')
    P.trova(r'^NEW d3:235 EVAL d3:64 EVAL d3:11 EVAL', p_canc, p_karma, nota='NEW della chiave a Pridgarm: a L002 la presta')
    p_clear = P.trova(r'^CLEARF d3:235 EVAL d3:2 EVAL$', p_contr, p_karma)
    p_no = P.trova(r'^KEYWORDS "n"$', p_karma)
    p_presta = P.trova(r'^GIVE d3:64 EVAL d3:11 EVAL d3:235 EVAL 0 VAR EVAL$')
    p_setf2 = P.uguale(p_presta + 1, r'^SETF d3:235 EVAL d3:2 EVAL$')
    p_sub = P.uguale(p_presta + 2, r'^SUBKARMA d3:5 EVAL$')
    v[('catalogo', ('passo', 'runa_giustizia', 'chiave_resa'), 'fonte')] = (
        "%s:%s, %d; src/converse/A060_Boskin.u6s:37" % (P.rel, intervallo(p_cerca, p_karma), p_setf2))
    v[('catalogo', ('passo', 'runa_giustizia', 'chiave_resa'), 'condizione.descrizione')] = (
        "dopo la restituzione (DELETE della chiave 64/11 dal portatore, %s, NEW a Pridgarm e CLEARF del bit 2 di "
        "Pridgarm: F6.5) lo stato torna identico a prima del prestito; e chi apre la "
        "cella con la chiave presa per Borseggio o uccidendo Pridgarm, o parla a Boskin con la Vista a raggi X, non "
        "accende mai il bit 2. Solo la storia dei passi distingue la restituzione (passo 'chiave' registrato, poi bit 2 "
        "spento), e le condizioni guardano solo lo stato attuale"
        % ('OBJCOUNT che riconta' if 'OBJCOUNT' in P.r(p_contr) else "OBJINPARTY che non la trova piu'"))
    _, forma_p = forma(P, 64, p_canc, p_contr, p_karma, 'Pridgarm', 'CLEARF 2 a %d e ADDKARMA 7' % p_clear, 'la')
    v[('indizi', 'runa_giustizia/chiave_resa', 'fonte')] = (
        "%s:%s (%s), %s" % (P.rel, intervallo(p_bit2, p_no - 1), forma_p.replace('DELETE 64 ', 'DELETE 64/11 '),
                            intervallo(p_presta, p_sub)))

    # --- Homer: il mantello di tempesta (+10 di karma, bit 4) ---
    h_patto = H.trova(r'^IF d3:235 d3:5 FLAG EVAL$')
    H.uguale(h_patto + 1, r'^JUMP L003$')
    h_l003 = H.trova(r'^L003:$')
    h_sub = H.trova(r'^SUBKARMA d3:10 EVAL$', h_l003)
    h_cerca, h_canc, h_contr, h_setf4 = consegna(H, 81, 0, r'^SETF d3:235 EVAL d3:4 EVAL$', h_l003,
                                                 'il mantello di tempesta')
    h_karma = H.trova(r'^ADDKARMA d3:10 EVAL$', h_contr, h_setf4)
    h_fine = H.trova(r'^BYE$', H.trova(r'Thanks for keeping your word', h_setf4))
    h_da, forma_h = forma(H, 81, h_canc, h_contr, h_karma, 'Homer', 'ADDKARMA 10 e SETF 4')
    forma_h = forma_h.replace(' a %d' % h_karma, ' a %s' % intervallo(h_karma, h_setf4))
    v[('catalogo', ('passo', 'mappa_strappata', 'mantello'), 'fonte')] = (
        "%s:%s (%s)" % (H.rel, intervallo(h_da, h_setf4), forma_h))
    v[('catalogo', ('traguardo', 'parola_di_pirata'), 'fonte')] = (
        "%s:%s (%s)" % (H.rel, intervallo(h_da, h_setf4), forma_h))
    v[('indizi', 'mappa_strappata/mantello', 'fonte')] = (
        "%s:%s, %s (%s; SUBKARMA 10 a %d)" % (H.rel, intervallo(h_patto, h_patto + 1), intervallo(h_l003, h_fine),
                                             forma_h, h_sub))

    # --- Morchella: lo scudo del Serpente in cambio del pezzo di mappa 405 (bit 7) ---
    m_lavoro = M.trova(r'^KEYWORDS "job"$')
    m_pira = M.trova(r'^BYE$', M.trova(r'^KEYWORDS "pira"$', m_lavoro))
    m_mappa = M.trova(r'^KEYWORDS "map"$')
    m_mappa_fine = M.trova(r'^JUMP L000$', m_mappa)
    m_scudo = M.trova(r'^KEYWORDS "shie,serp,magi"$')
    m_cerca, m_canc, m_contr, m_setf7 = consegna(M, 16, 0, r'^SETF d3:235 EVAL d3:7 EVAL$', oggetto='lo scudo magico')
    m_pezzo = M.trova(r'^GIVE d4:405 EVAL d3:0 EVAL d3:235 EVAL 0 VAR EVAL$', m_setf7)
    m_da, forma_m = forma(M, 16, m_canc, m_contr, m_setf7, 'Morchella', 'SETF 7')
    forma_m += ', GIVE 405 da Morchella al portatore a %d' % m_pezzo
    v[('catalogo', ('passo', 'mappa_strappata', 'pezzo_405'), 'fonte')] = (
        "%s:%s (%s)" % (M.rel, intervallo(m_da, m_pezzo), forma_m))
    v[('indizi', 'mappa_strappata/pezzo_405', 'fonte')] = (
        "%s:%s (Dupre, pirati), %s, %s (%s); src/converse/B053_Gherick.u6s:38-51, 95-120; mappa/web/dati/"
        "personaggi.json (PNG 156 con il pezzo 405)" % (M.rel, intervallo(m_lavoro, m_pira),
                                                         intervallo(m_mappa, m_mappa_fine),
                                                         intervallo(m_scudo, m_pezzo), forma_m))
    return v, (S, E, P, H, M)


# ----- applica e scrive ---------------------------------------------------------------------------------------------
def applica(cat, ind, v):
    """Mette i testi di v nelle voci; rende l'elenco di (voce, campo, prima, dopo) cambiati."""
    cambi = []
    for (f, chiave, campo), testo in sorted(v.items(), key=lambda x: repr(x[0])):
        if f == 'catalogo' and chiave[0] == 'passo':
            q = next((q for q in cat['quest'] if q['id'] == chiave[1]), None)
            voce = q and next((p for p in q['passi'] if p['id'] == chiave[2]), None)
            nome = '%s/%s' % chiave[1:]
        elif f == 'catalogo':
            voce = next((t for t in cat['traguardi'] if t['id'] == chiave[1]), None)
            nome = 'traguardo ' + chiave[1]
        else:
            voce, nome = ind.get(chiave), 'indizio ' + chiave
        if voce is None:
            raise Errore('%s: non c\'e\' nel sito' % nome)
        dove, k = voce, campo
        if '.' in campo:
            a, k = campo.split('.')
            dove = voce[a]
        if k not in dove:
            raise Errore('%s: manca il campo %s' % (nome, campo))
        if dove[k] != testo:
            cambi.append((nome, campo, dove[k], testo))
            dove[k] = testo
    return cambi


def paws_con_mortude(cat, mod):
    """Decisione dell'utente del 9/10/2026 (PROGETTO_F6.md par. 7): dalla F6.5 il nome di Mortude (PNG 101) si accende
    alla chiave del nome (D34 a), quindi il traguardo «Di casa a Paws» lo conta, dopo Thindle (100). Rende i cambi come
    applica()."""
    righe = open(os.path.join(mod, 'B002_Mortude.u6s'), encoding='latin-1').read().split('\n')
    n = next((i + 1 for i, r in enumerate(righe) if re.match(r'^\s*SETF d3:235 EVAL 0 EVAL\s*$', r)), None)
    if n is None:
        raise Errore('B002_Mortude.u6s: manca il SETF del bit 0 (D34 a)')
    t = next((t for t in cat['traguardi'] if t['id'] == 'di_casa_a_paws'), None)
    if t is None:
        raise Errore('traguardo di_casa_a_paws: non c\'e\' nel sito')
    cambi = []
    di = t['condizione']['di']
    if not any(f.get('npc') == 101 and f.get('bit') == 0 for f in di):
        i = next((k for k, f in enumerate(di) if f.get('npc') == 100), None)
        if i is None:
            raise Errore('di_casa_a_paws: manca Thindle (100), dopo cui va Mortude')
        prima = json.dumps(di, ensure_ascii=False)
        di.insert(i + 1, {'tipo': 'flag', 'npc': 101, 'bit': 0})
        cambi.append(('traguardo di_casa_a_paws', 'condizione', prima, json.dumps(di, ensure_ascii=False)))
    cit = ('mod/converse/B002_Mortude.u6s:%d (F6.5, D34: il nome di Mortude ora si accende; aggiunto il 9/10/2026 su '
           'decisione dell\'utente); src/converse/' % n)
    fonte = re.sub(r'mod/converse/B002_Mortude\.u6s:\d+ \(F6\.5, D34[^)]*\); src/converse/', '', t['fonte'])
    dopo = fonte.replace('B001_Thindle.u6s:17; ', 'B001_Thindle.u6s:17; ' + cit, 1)
    if dopo == fonte:
        raise Errore('di_casa_a_paws: nella fonte manca «B001_Thindle.u6s:17; »')
    if dopo != t['fonte']:
        cambi.append(('traguardo di_casa_a_paws', 'fonte', t['fonte'], dopo))
        t['fonte'] = dopo
    return cambi


def frasi_vietate(testi):
    out = []
    for nome, t in testi.items():
        for r in FRASI_VIETATE:
            for m in re.finditer(r, t.lower()):
                out.append('%s: «%s»' % (nome, m.group(0)))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--scrivi', action='store_true', help='scrive catalogo.json e indizi.json')
    ap.add_argument('--mod', default=os.path.join(PROGETTO, 'mod', 'converse'), help='i listati modificati')
    ap.add_argument('--web', default=os.path.join(PROGETTO, 'mappa', 'web'), help='il sito (scrive in dati/)')
    a = ap.parse_args()
    dati = os.path.join(a.web, 'dati')
    try:
        v, _ = voci(a.mod)
        cat = json.load(open(os.path.join(dati, 'catalogo.json'), encoding='utf-8'))
        ind = json.load(open(os.path.join(dati, 'indizi.json'), encoding='utf-8'))
        cambi = applica(cat, ind, v) + paws_con_mortude(cat, a.mod)
    except Errore as x:
        print('ERRORE: %s' % x)
        return 1
    for nome, campo, prima, dopo in cambi:
        print('%s, %s:\n  prima: %s\n  dopo:  %s' % (nome, campo, prima, dopo))
    testi = {'catalogo.json': json.dumps(cat, ensure_ascii=False, indent=1),          # senza a capo in fondo
             'indizi.json': json.dumps(ind, ensure_ascii=False, indent=1) + '\n'}
    vietate = frasi_vietate(testi)
    for x in vietate:
        print('FRASE VIETATA: ' + x)
    if vietate:
        return 1
    print('%d voci, %d cambiate' % (len(v), len(cambi)))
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
