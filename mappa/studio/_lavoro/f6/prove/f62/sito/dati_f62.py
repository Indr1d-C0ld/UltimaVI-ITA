#!/usr/bin/env python3
"""F6.2 e F6.3: i dati del sito per «Il mondo si accorge di te» (mappa/studio/PROGETTO_F6.md §3.3, D12-D19 tutte a, §2.3;
bozze in mappa/studio/_lavoro/f6/reazioni.md §5 e §10, con le correzioni della revisione, §3.3 e §8.1). Nella F6.2 il
lotto R1 (le imprese); dalla F6.3 (9/10/2026) anche i lotti R2 (Skara Brae dopo Quenton) e R3 (i compagni e il karma
basso): un generatore solo per i tre lotti, cosi' non c'e' un ordine fra due script che scrivono gli stessi file.

Scrive in mappa/web/dati/:
  reazioni.json  le reazioni che i listati di mod/converse dicono davvero: chi parla, il bit «già detto», il lotto, il
                 tipo, «di chi è lo stato» (stato_di, §2.3: per la F7), il passo del catalogo a cui si lega, l'argomento
                 («Ti ha parlato di…»), il riassunto senza spoiler, la riga del diario al «tu» (il cronista la scrive
                 quando il bit si accende), la battuta italiana (dal listato e da traduzione/dialoghi.po), e per quelle
                 del karma la soglia e il punto in cui il bit si rispegne; la fonte con le righe del listato;
  catalogo.json  i quattro traguardi (D3 a, D19 a) dopo in_buone_mani: «Sulla bocca di tutti», «Skara Brae ricorda
                 Quenton», «Le malelingue» (segreto), «Un gargoyle a corte» (segreto), con i bit delle reazioni che ci
                 sono; un traguardo senza nessuna reazione nei listati non si scrive (Skara Brae e' entrato con la F6.3);
  indizi.json    l'indizio esplicito di missione_avatar/otto_rune: «Lord British vorrà vederle» (D16 a, §3.2), se R01
                 c'è, con le rune che Lord British conta lette dalla condizione vera del listato.

Le reazioni si riconoscono nei listati, non si danno per scritte: per ciascuna del piano (PIANO, qui sotto: le 33 del
§3.3) si cerca nel listato di mod/converse il SETF del suo bit su d3:235, l'IF che apre il blocco (con la guardia
«già detto», salvo Nystul, che lo dice sempre) e i TEXT fino all'ENDIF; la condizione si confronta con quella del piano
(bozza mappa/studio/_lavoro/f6/prove/reazioni/reazioni.json); per il karma si legge l'IF che spegne il bit. Se gli
agenti dei dialoghi hanno scritto i loro elenchi (prove/f62/dialoghi/elenco.json per il lotto R1, prove/f63/dialoghi/
elenco.json per R2 e R3), ci si allinea a quelli, uniti (a parita' di id vale l'ultimo): le reazioni sono le loro, e chi
parla e il bit devono tornare con il piano e col listato. Argomento, riga di diario e riassunto sono al «tu» (si ferma
se trova il «voi»). Se le righe cambiano, basta rilanciare (si ferma se qualcosa non torna), poi
mappa/strumenti/genera_album.py, che esclude dall'album i bit di reazioni.json, e il banco del cronista
(f6/prove/f61/cronista/banco_cronista.py, prove F6.2 e F6.3).

  dati_f62.py                     dice che cosa cambierebbe (nessuna scrittura)
  dati_f62.py --scrivi            scrive reazioni.json, catalogo.json e indizi.json (stessa indentazione di oggi)
  dati_f62.py --mod DIR --web DIR prova su altri listati e un'altra copia del sito (per il banco)
  dati_f62.py --po FILE --elenco F1 F2  un altro .po, altri elenchi dei dialoghi (prove con listati finti:
                                  f6/prove/f63/sito/finto_f63.py)
"""
import argparse
import json
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
PROGETTO = os.path.abspath(os.path.join(QUI, *['..'] * 7))      # /data/claude/ultima6
sys.path.insert(0, os.path.join(PROGETTO, 'tools'))
sys.path.insert(0, os.path.join(PROGETTO, 'mappa', 'strumenti'))
import u6po            # noqa: E402
from genera_album import pulisci     # noqa: E402  (il testo di dialogo leggibile fuori dal gioco, come l'album)

PRIMA = os.path.join(QUI, 'prima')     # i file del sito di prima della F6.2 (prima_f62), base dei ritocchi
# gli elenchi degli agenti dei dialoghi: il lotto R1 (F6.2) e i lotti R2 e R3 (F6.3); quelli che ci sono, uniti
ELENCHI = [os.path.join(QUI, '..', 'dialoghi', 'elenco.json'),
           os.path.join(QUI, '..', '..', 'f63', 'dialoghi', 'elenco.json')]
BOZZA = os.path.join(QUI, '..', '..', 'reazioni', 'reazioni.json')
avvisi = []


def R(id_, sid, npc, bit, lotto, tipo, passo, argomento, diario, riassunto, **altro):
    v = {'id': id_, 'sid': sid, 'npc': npc, 'bit': bit, 'lotto': lotto, 'tipo': tipo, 'passo': passo,
         'argomento': argomento, 'diario': diario, 'riassunto': riassunto}
    v.update(altro)
    return v


# Il piano: le 33 reazioni del §3.3 (D12 a: le 30 e le tre facoltative). Bit dalla tabella del §2.3 (f6/reazioni.md
# §7); argomento, riga di diario e riassunto sono del sito: al «tu» (§2.2 regola 10, f6/reazioni.md:816-817), senza
# genere dell'Avatar, senza dire l'impresa nel riassunto oltre il necessario (lo si legge solo con lo spoiler «Tutto»,
# f6/reazioni.md §10.8). R04 e R32: «meditato», non «pregato» (§3.3, rilievo G3). Il passo e' quello del catalogo che
# l'impresa compie (f6/reazioni.md §6); per R26 il fuoco fatuo accende il bit 0 a ogni incontro, che il catalogo non ha
# come passo: vale la missione.
PIANO = [
    # --- lotto R1, le imprese (F6.2) ---
    R('R01', 'A005_Lord_British', 5, 1, 'R1', 'impresa', 'missione_avatar/otto_rune',
      'delle otto rune ritrovate', 'Lord British saluta le otto rune ritrovate.',
      'Lord British loda chi ha ritrovato tutte e otto le rune delle virtù.'),
    R('R02', 'A005_Lord_British', 5, 2, 'R1', 'lingua', 'terra_gargoyle/lingua',
      'della lingua dei gargoyle', 'Lord British sa che parli la lingua dei gargoyle.',
      'Lord British viene a sapere che hai imparato la lingua dei gargoyle.'),
    R('R03', 'A005_Lord_British', 5, 3, 'R1', 'karma', None,
      'delle voci sulle tue azioni', 'Lord British ti rimprovera: a corte giungono voci sulle tue azioni.',
      'Quando il tuo karma scende sotto 40, Lord British ti richiama: il popolo guarda all\'Avatar.'),
    R('R04', 'A007_Geoffrey', 7, 1, 'R1', 'impresa', 'santuari/santuario_1',
      'della tua meditazione all\'altare della Compassione',
      'Geoffrey sa che hai meditato all\'altare della Compassione.',
      'Geoffrey viene a sapere che hai meditato all\'altare della Compassione, dove i suoi uomini non erano riusciti.'),
    R('R05', 'A007_Geoffrey', 7, 2, 'R1', 'compagnia', 'terra_gargoyle/beh_lem',
      'di Beh Lem, il gargoyle che viaggia con te', 'Geoffrey vede Beh Lem nella tua compagnia.',
      'Geoffrey reagisce alla vista di un gargoyle nella tua compagnia.'),
    R('R06', 'A007_Geoffrey', 7, 3, 'R1', 'karma', None,
      'delle tue azioni, da rimediare', 'Geoffrey non finge di non vedere: ti chiede di rimediare alle tue azioni.',
      'Quando il tuo karma scende sotto 20, Geoffrey te lo fa notare.'),
    R('R07', 'A006_Nystul', 6, 1, 'R1', 'impresa', 'libro_profezie/prima_lettura',
      'del libro che hai portato a Mariah', 'Nystul sa che hai portato il libro a Mariah.',
      'Nystul viene a sapere che hai portato a Mariah il libro da decifrare.', sempre=True),
    R('R08', 'A033_Mariah', 33, 1, 'R1', 'lingua', 'terra_gargoyle/lingua',
      'della lingua dei gargoyle', 'Mariah vorrebbe imparare da te la lingua dei gargoyle.',
      'Mariah, che studia le lingue antiche, viene a sapere che parli la lingua dei gargoyle.'),
    R('R09', 'A015_Anya', 15, 6, 'R1', 'impresa', 'runa_compassione/runa',
      'della runa che Ariana ti ha prestato', 'Anya sa che Ariana ti ha prestato la sua runa.',
      'Anya parla della runa che sua figlia ti ha prestato.', solo_se=[{'npc': 13, 'bit': 5, 'acceso': False}],
      alternativa='R10'),
    R('R10', 'A015_Anya', 15, 6, 'R1', 'impresa', 'runa_compassione/runa',
      'della bugia che hai detto ad Ariana', 'Anya sa della bugia che hai detto ad Ariana.',
      'Anya viene a sapere come hai avuto la runa di sua figlia.', solo_se=[{'npc': 13, 'bit': 5, 'acceso': True}],
      alternativa='R09'),
    R('R11', 'A025_Cullen', 25, 1, 'R1', 'compagnia', 'sherry/si_unisce',
      'di Sherry, la topolina che viaggia con te', 'Cullen scopre Sherry nel suo forno, e per stavolta chiude un occhio.',
      'Cullen il fornaio si accorge della topolina che viaggia con te.'),
    R('R12', 'A044_Nomaan', 44, 1, 'R1', 'impresa', 'runa_valore/runa',
      'della Runa del Valore', 'Nomaan riconosce la Runa del Valore che il ratto gli aveva portato via.',
      'Nomaan riconosce la runa che aveva perduto.'),
    R('R13', 'A059_Lenora', 59, 2, 'R1', 'impresa', 'runa_giustizia/runa',
      'della Runa della Giustizia', 'Lenora sa che la Runa della Giustizia è stata ritrovata.',
      'Lenora viene a sapere che la runa della sua città è stata ritrovata.'),
    R('R14', 'A060_Boskin', 60, 2, 'R1', 'impresa', 'runa_giustizia/runa',
      'della runa trovata sotto la pianta', 'Boskin sa che hai trovato la runa sotto la pianta.',
      'Boskin, dalla sua cella, viene a sapere che il suo nascondiglio è stato trovato.'),
    R('R15', 'A066_Gwenno', 66, 1, 'R1', 'impresa', 'runa_sacrificio/gilda',
      'della gilda degli artigiani', 'Gwenno sa che ora fai parte della gilda di Selganor.',
      'Gwenno viene a sapere che fai parte della gilda degli artigiani di Minoc.'),
    R('R16', 'A094_Conor', 94, 1, 'R1', 'impresa', 'runa_umilta/runa',
      'di ciò che hai detto di lui a Lord Antonio',
      'Conor sa che l\'hai indicato a Lord Antonio come l\'uomo più umile del paese.',
      'Conor viene a sapere che cosa hai detto di lui a Lord Antonio.'),
    R('R17', 'A089_Marney', 89, 1, 'R1', 'impresa', 'runa_spiritualita/runa',
      'della runa nascosta da suo padre', 'Marney vede la runa che suo padre aveva nascosto nella sua cassa del corredo.',
      'Marney vede la runa che suo padre aveva nascosto.'),
    R('R31', 'A039_Aganar', 39, 1, 'R1', 'impresa', 'runa_onesta/runa',
      'della Runa dell\'Onestà e di Beyvin', 'Aganar apprende da te la morte di Beyvin.',
      'Lord Aganar riconosce la runa che aveva affidato a un vecchio amico.',
      stato_nota='ciò che dice tocca il mondo: da allora Aganar sa che Beyvin è morto (D18 a)'),
    R('R32', 'B025_Gertan', 124, 1, 'R1', 'impresa', 'santuari/santuario_1',
      'della tua meditazione all\'altare della Compassione',
      'Gertan sa che hai recitato il mantra all\'altare dove caddero i suoi uomini.',
      'Gertan, ferito a Cove, viene a sapere della tua meditazione all\'altare della Compassione.'),
    # --- lotto R2, Skara Brae dopo Quenton (F6.3) ---
    # R18: le ultime parole gliele riferisce l'Avatar, e lei parla di suo padre («ti ha parlato delle ultime parole di
    # suo padre» rovesciava le parti, F6.3)
    R('R18', 'A089_Marney', 89, 2, 'R2', 'impresa', 'fantasma_quenton/pace',
      'di suo padre, che ha trovato pace', 'A Skara Brae, Marney sa chi ha ucciso suo padre.',
      'Marney ascolta da te le ultime parole di suo padre.'),
    R('R19', 'A085_Marta', 85, 1, 'R2', 'impresa', 'fantasma_quenton/pace',
      'delle notti tornate tranquille', 'Marta torna a dormire tutta la notte.',
      'Marta si accorge che il fantasma non si fa più vedere.'),
    R('R20', 'A083_Gideon', 83, 1, 'R2', 'impresa', 'fantasma_quenton/pace',
      'del vecchio Quen', 'Gideon alza il boccale al vecchio Quen.',
      'Gideon capisce chi era il fantasma che Marta aveva visto.'),
    R('R21', 'A086_Yorl', 86, 1, 'R2', 'impresa', 'fantasma_quenton/confronto',
      'di Michael', 'Yorl sa chi era l\'assassino di Quenton.',
      'Yorl viene a sapere chi aveva ucciso Quenton.'),
    R('R22', 'A082_Trenton', 82, 1, 'R2', 'impresa', 'fantasma_quenton/confronto',
      'dei gargoyle che non c\'entravano', 'Trenton sa che i gargoyle non c\'entravano con la morte di Quenton.',
      'Trenton scopre di aver cercato i colpevoli sbagliati.'),
    R('R23', 'A084_Stivius', 84, 1, 'R2', 'impresa', 'fantasma_quenton/confronto',
      'di quella notte', 'Stivius ammette che dei gargoyle parlava perché ne parlavano tutti.',
      'Stivius, il testimone di quella notte, torna su ciò che aveva detto.'),
    # --- lotto R3, i compagni e il karma basso (F6.3) ---
    # In ordine di personaggio, come il lotto R1 (Dupre, Shamino, Iolo, Chuckles), e per ciascuno l'impresa prima del
    # karma, come nei listati: e' l'ordine della scheda dei Personaggi e degli Annali (F6.3)
    # R24: l'argomento come quello di R05, la stessa compagnia (la bozza aveva «del vostro compagno gargoyle», al «voi»
    # dei dialoghi; il sito parla al «tu», F6.3)
    R('R24', 'A002_Dupre', 2, 1, 'R3', 'compagnia', 'terra_gargoyle/beh_lem',
      'di Beh Lem, il gargoyle che viaggia con te', 'Dupre dorme con un occhio aperto da quando Beh Lem viaggia con te.',
      'Dupre dice la sua sul gargoyle che viaggia con la compagnia.'),
    R('R27', 'A002_Dupre', 2, 2, 'R3', 'karma', None,
      'di come la gente guarda la compagnia', 'Dupre non è contento di come la gente guarda la compagnia.',
      'Quando il tuo karma scende sotto 40, Dupre se ne accorge.'),
    R('R26', 'A003_Shamino', 3, 1, 'R3', 'impresa', None,
      'dei fuochi fatui', 'Shamino sa che hai parlato con un fuoco fatuo.',
      'Shamino si stupisce che i fuochi fatui parlino.', missione='fuochi_fatui'),
    # R29: «che vi evitano» era un «voi»; il sito dice «la compagnia», come il riassunto e R27, R28 (F6.3)
    R('R29', 'A003_Shamino', 3, 2, 'R3', 'karma', None,
      'delle bestie che evitano la compagnia', 'Shamino nota che le bestie della foresta evitano la compagnia.',
      'Quando il tuo karma scende sotto 40, Shamino lo legge nella foresta.'),
    R('R25', 'A004_Iolo', 4, 1, 'R3', 'lingua', 'terra_gargoyle/lingua',
      'della lingua dei gargoyle', 'Iolo prova a mettere in musica la lingua dei gargoyle.',
      'Iolo si interessa alla lingua dei gargoyle che hai imparato.'),
    R('R28', 'A004_Iolo', 4, 2, 'R3', 'karma', None,
      'di una canzone poco lusinghiera', 'Iolo ha sentito un menestrello cantare male della compagnia.',
      'Quando il tuo karma scende sotto 40, Iolo ne sente cantare.'),
    R('R33', 'A010_Chuckles', 10, 2, 'R3', 'impresa', 'caccia_chuckles/smith',
      'del cavallo che parla', 'Chuckles ride: il cavallo ha parlato.',
      'Chuckles vuole sapere com\'è finita la caccia al suo indizio.'),
    R('R30', 'A010_Chuckles', 10, 1, 'R3', 'karma', None,
      'della tua aureola', 'Chuckles canta una filastrocca sulla tua virtù perduta.',
      'Quando il tuo karma scende sotto 20, Chuckles ne fa una filastrocca.'),
]
PER_ID = {r['id']: r for r in PIANO}
# Il sito parla al «tu» (§2.2 regola 10): argomento, riga di diario e riassunto senza il «voi» dei dialoghi (F6.3: la
# bozza di R24 e di R29 l'aveva)
VOI = re.compile(r"\b(avete|siete|vostr[aeio]|voi|vi)\b", re.I)
for _r in PIANO:
    for _k in ('argomento', 'diario', 'riassunto'):
        if VOI.search(_r[_k]):
            sys.exit("%s: %s «%s» e' al «voi», il sito parla al «tu»" % (_r['id'], _k, _r[_k]))
# L'argomento segue «ti ha parlato» negli Annali («Lord British ti ha parlato della lingua dei gargoyle», statistiche.js)
# e, senza la preposizione, il titolo «Ti ha parlato di…» nella scheda («La lingua dei gargoyle», personaggi.js,
# temaDi): deve cominciare con «di» o con una sua forma articolata (correzione del collaudo del sito, 9/10)
DI_ARTICOLATA = re.compile(r"^(dell'|della |delle |dello |degli |dei |del |di |d')")
for _r in PIANO:
    if not DI_ARTICOLATA.match(_r['argomento']):
        sys.exit("%s: l'argomento «%s» non comincia con «di» o con una sua forma articolata (personaggi.js, temaDi)"
                 % (_r['id'], _r['argomento']))
# le soglie del karma (D14 a): 40 per Lord British e i compagni, 20 per Geoffrey e Chuckles; il bit si rispegne dieci
# punti sopra (§3.3, rilievo M6 della revisione)
SOGLIA = {'R03': 40, 'R27': 40, 'R28': 40, 'R29': 40, 'R06': 20, 'R30': 20}

# la fase che ha scritto ciascun lotto (per le fonti dei traguardi)
FASE = {'R1': 'F6.2', 'R2': 'F6.3', 'R3': 'F6.3'}

# I quattro traguardi (D19 a; f6/reazioni.md §10.4), con chi ne fa parte. «Sulla bocca di tutti»: le imprese del lotto
# R1, senza il karma e senza Beh Lem (che e' «Un gargoyle a corte»); con D12 a ci sono anche Boskin e Gertan, che la
# ricerca lasciava fuori perche' facoltativi. Nessuno descrive l'impresa prima che la si faccia.
TRAGUARDI = [
    {'id': 'sulla_bocca_di_tutti', 'titolo': 'Sulla bocca di tutti',
     'descrizione': 'Senti tutte le voci sulle imprese della tua missione, dal castello di Lord British alle città '
                    'delle rune.',
     'categoria': 'incontri', 'segreto': False, 'tipo': 'tutte',
     'chi': lambda r: r['lotto'] == 'R1' and r['tipo'] != 'karma' and r['id'] != 'R05'},
    # la descrizione della F6.2 diceva «quando non c'è più nulla da nascondere»: il traguardo non e' segreto (D19 a), e
    # quella frase anticipava che c'e' qualcosa da scoprire. Ora dice solo chi parla (F6.3)
    {'id': 'skara_brae_ricorda', 'titolo': 'Skara Brae ricorda Quenton',
     'descrizione': 'Senti tutte le voci di Skara Brae sul vecchio Quenton, da sua figlia ai compaesani.',
     'categoria': 'incontri', 'segreto': False, 'tipo': 'tutte', 'chi': lambda r: r['lotto'] == 'R2'},
    {'id': 'le_malelingue', 'titolo': 'Le malelingue',
     'descrizione': 'Lascia scendere il karma tanto che qualcuno te lo faccia notare.',
     'categoria': 'virtù', 'segreto': True, 'tipo': 'una', 'chi': lambda r: r['tipo'] == 'karma'},
    {'id': 'un_gargoyle_a_corte', 'titolo': 'Un gargoyle a corte',
     'descrizione': 'Viaggia con un gargoyle nella compagnia, e senti che cosa ne pensa chi i gargoyle li ha sempre '
                    'combattuti.',
     'categoria': 'incontri', 'segreto': True, 'tipo': 'una', 'chi': lambda r: r['id'] in ('R05', 'R24')},
]


# ----- i listati --------------------------------------------------------------------------------------------------
class Listato:
    """Le righe di un listato (numeri da 1), con il percorso relativo al progetto per le fonti."""
    def __init__(self, cartella, nome):
        self.nome = nome
        self.percorso = os.path.join(cartella, nome + '.u6s')
        rel = os.path.relpath(self.percorso, PROGETTO)
        self.rel = rel if not rel.startswith('..') else self.percorso
        self.righe = open(self.percorso, encoding='latin-1').read().split('\n') if os.path.exists(self.percorso) else None

    def codice(self, i):
        r = self.righe[i - 1]
        return '' if r.lstrip().startswith(';') else r.strip()


def testo_di(riga):
    """Il testo di un TEXT, come lo legge il .po (genera_album.py)."""
    m = re.match(r'^TEXT "((?:[^"\\]|\\.)*)"$', riga)
    return m.group(1).encode('latin-1').decode('unicode_escape') if m else None


def guardia_prima(l, se, fine, bit):
    """La riga dell'IF che, poco sopra il blocco, lo salta quando il bit «già detto» e' acceso (IF ... d3:235 d3:bit FLAG
    LOR, JUMP a un'etichetta dopo l'ENDIF del blocco): e' la forma di R01, con la condizione divisa in due IF. None se
    non c'e'."""
    for i in range(se - 1, max(0, se - 12), -1):
        c = l.codice(i)
        if re.match(r'^L\d+:$', c):
            break
        if c.startswith('IF ') and 'd3:235 d3:%d FLAG' % bit in c and l.codice(i + 2) == 'ENDIF':
            m = re.match(r'^JUMP (L\d+)$', l.codice(i + 1))
            dove = next((n for n in range(1, len(l.righe) + 1) if m and l.codice(n) == m.group(1) + ':'), None)
            if dove and dove > fine:
                return i
    return None


def blocchi(l, bit):
    """I blocchi che accendono il bit «già detto» bit nel listato l (di solito uno; R09 e R10 ne hanno due sullo stesso
    bit di Anya): [{setf, se, fine, cond, guardia, testi, uscita, rispegne}], vuota se il listato non accende quel bit.
    setf/se/fine sono righe; cond la condizione dell'IF senza la guardia «già detto»; guardia vero se l'IF la controlla
    (Nystul no, D13 a); testi i TEXT dall'IF all'ENDIF; uscita BYE o il JUMP che lo chiude; rispegne (soglia, riga)
    dell'IF che spegne il bit col karma risalito (CLEARF)."""
    if l.righe is None:
        return []
    setf = 'SETF d3:235 EVAL d3:%d EVAL' % bit
    clear = 'CLEARF d3:235 EVAL d3:%d EVAL' % bit
    rispegne = None
    for i in range(1, len(l.righe) + 1):
        if l.codice(i) == clear:
            m = re.match(r'^IF 20 VAR d3:(\d+) GE EVAL$', l.codice(i - 1)) if i > 1 else None
            rispegne = (int(m.group(1)), i) if m else (None, i)
    fuori = []
    for s in [i for i in range(1, len(l.righe) + 1) if l.codice(i) == setf]:
        se = next((i for i in range(s - 1, 0, -1) if l.codice(i).startswith('IF ')), None)
        if se is None or any(l.codice(i) == 'ENDIF' for i in range(se + 1, s)):
            sys.exit('%s:%d: il SETF %d non sta dentro un IF' % (l.rel, s, bit))
        fine = next((i for i in range(s + 1, len(l.righe) + 1) if l.codice(i) == 'ENDIF'), None)
        if fine is None:
            sys.exit('%s:%d: manca l\'ENDIF del blocco del bit %d' % (l.rel, se, bit))
        espr = l.codice(se)[3:]
        if not espr.endswith(' EVAL'):
            sys.exit('%s:%d: IF senza EVAL' % (l.rel, se))
        espr = espr[:-5].strip()
        gate = 'd3:235 d3:%d FLAG d3:0 EQ' % bit
        guardia = gate in espr
        cond = espr
        if guardia:
            if espr.endswith(' ' + gate + ' LAND'):
                cond = espr[:-len(gate) - 5].strip()
            elif espr.startswith(gate + ' '):
                cond = espr[len(gate):].strip()
                cond = cond[:-5].strip() if cond.endswith(' LAND') else cond
            else:
                avvisi.append('%s:%d: la guardia «già detto» non e\' in testa ne\' in coda: %s' % (l.rel, se, espr))
        testi = [(i, testo_di(l.codice(i))) for i in range(se + 1, fine) if l.codice(i).startswith('TEXT ')]
        uscita = next((l.codice(i) for i in range(s + 1, fine) if l.codice(i) == 'BYE' or l.codice(i).startswith('JUMP ')),
                      None)
        prima = None
        if not guardia:
            prima = guardia_prima(l, se, fine, bit)
            if prima is not None:
                # la condizione intera: non (IF di prima) e (IF del blocco); la guardia e' nell'IF di prima
                guardia = True
                cond = 'NOT(%s) AND (%s)' % (l.codice(prima)[3:-5].strip(), espr)
        fuori.append({'setf': s, 'se': se if prima is None else prima, 'se_blocco': se, 'fine': fine, 'cond': cond,
                      'guardia': guardia, 'diviso': prima is not None, 'testi': testi, 'uscita': uscita,
                      'rispegne': rispegne})
    return fuori


def distingue(c, solo_se):
    """La condizione c distingue i bit di solo_se come il sito (il bit acceso, o spento con «d3:0 EQ»)."""
    c = norma(c)
    for x in solo_se:
        pezzo = 'd3:%d d3:%d FLAG' % (x['npc'], x['bit'])
        spento = pezzo + ' d3:0 EQ'
        if x['acceso'] and (pezzo not in c or spento in c) or not x['acceso'] and spento not in c:
            return False
    return True


def norma(c):
    return ' '.join(c.split())


def leggi_elenco(percorsi):
    """Gli elenchi degli agenti dei dialoghi (prove/f62/dialoghi/elenco.json, di reazioni_f62.py; prove/f63/dialoghi/
    elenco.json per i lotti R2 e R3), uniti: a parita' di id vale l'ultimo. None se non ce n'e' nessuno."""
    fuori = None
    for p in percorsi:
        uno = leggi_un_elenco(p)
        if uno is not None:
            fuori = dict(fuori or {})
            fuori.update(uno)
    return fuori


def leggi_un_elenco(percorso):
    """Un elenco: {'reazioni': [...]} o una lista di voci con 'id'; di ogni voce servono il PNG e il bit «già detto»
    ('bit_gia_detto': {npc, bit}, o 'npc' e 'bit') e il listato se lo dice ('listato', 'sid' o 'file')."""
    if not os.path.exists(percorso):
        return None
    d = json.load(open(percorso, encoding='utf-8'))
    if isinstance(d, dict) and isinstance(d.get('reazioni'), (list, dict)):
        d = d['reazioni']
    voci = list(d.values()) if isinstance(d, dict) else d
    if isinstance(d, dict):
        for k, v in d.items():
            if isinstance(v, dict):
                v.setdefault('id', k)
    fuori = {}
    for v in voci:
        if not isinstance(v, dict) or not re.match(r'^R\d\d$', str(v.get('id', ''))):
            sys.exit('%s: voce senza un id «Rnn»: %r' % (percorso, v))
        fuori[v['id']] = v
    return fuori


# ----- le reazioni -------------------------------------------------------------------------------------------------
def reazioni(mod, po, album, elenco):
    bozza = json.load(open(BOZZA, encoding='utf-8'))
    nomi = {a['id']: a['nome'] for a in album}
    uscite, fonti_setf = [], {}
    for p in PIANO:
        l = Listato(mod, p['sid'])
        tutti = blocchi(l, p['bit'])
        if p.get('solo_se'):
            tutti = [x for x in tutti if distingue(x['cond'], p['solo_se'])]
        if len(tutti) > 1:
            avvisi.append('%s: %s accende il bit %d in %d blocchi (%s): vale il primo' % (
                p['id'], l.rel, p['bit'], len(tutti), ', '.join(str(x['setf']) for x in tutti)))
        b = tutti[0] if tutti else None
        e = elenco.get(p['id']) if elenco is not None else None
        if elenco is not None and e is None:
            if b:
                avvisi.append('%s: %s accende il bit %d, ma %s non e\' nell\'elenco dei dialoghi: resta fuori'
                              % (p['id'], l.rel, p['bit'], p['id']))
            continue
        if e is not None:
            gd = e.get('bit_gia_detto') if isinstance(e.get('bit_gia_detto'), dict) else {}
            npc, bit = gd.get('npc', e.get('npc')), gd.get('bit', e.get('bit'))
            if npc is None or bit is None or int(npc) != p['npc'] or int(bit) != p['bit']:
                sys.exit('%s: l\'elenco dice PNG %s bit %s, il piano %d/%d' % (p['id'], npc, bit, p['npc'], p['bit']))
            sid = e.get('listato') or e.get('sid') or e.get('file')
            if sid and os.path.splitext(os.path.basename(str(sid)))[0] != p['sid']:
                sys.exit('%s: l\'elenco dice il listato %s, il piano %s' % (p['id'], sid, p['sid']))
            if not b:
                sys.exit('%s: e\' nell\'elenco dei dialoghi, ma %s non accende il bit %d' % (p['id'], l.rel, p['bit']))
        if not b:
            continue
        # la condizione: quella del piano (la bozza), o per il karma e per R09/R10 i pezzi che il sito usa
        attesa = norma(bozza.get(p['id'], {}).get('cond', ''))
        if attesa and norma(b['cond']) != attesa:
            avvisi.append('%s: la condizione di %s:%d e\' «%s», la bozza «%s»' % (p['id'], l.rel, b['se'], b['cond'], attesa))
        if p.get('sempre') and b['guardia']:
            avvisi.append('%s: Nystul dovrebbe dirla sempre (D13 a), ma %s:%d ha la guardia «già detto»' % (p['id'], l.rel, b['se']))
        if not p.get('sempre') and not b['guardia']:
            sys.exit('%s: %s:%d non controlla il bit «già detto» %d' % (p['id'], l.rel, b['se'], p['bit']))
        v = {k: p[k] for k in ('id', 'npc') if k in p}
        v['nome'] = nomi.get(p['npc'], p['sid'].split('_', 1)[1].replace('_', ' '))
        v.update({k: p[k] for k in ('bit', 'lotto', 'tipo')})
        # di chi e' lo stato (§2.3, per la F7): tutti i bit «già detto» sono del giocatore
        v['stato_di'] = 'giocatore'
        if p.get('stato_nota'):
            v['stato_nota'] = p['stato_nota']
        v['passo'] = p['passo']
        if p.get('missione'):
            v['missione'] = p['missione']
        for k in ('argomento', 'riassunto', 'diario'):
            v[k] = p[k]
        # la battuta: i TEXT del blocco, tradotti
        pezzi, mancano = [], 0
        for i, en in b['testi']:
            x = po.get((p['sid'], en))
            if x is None or not x.msgstr:
                mancano += 1
            pezzi.append(x.msgstr if x is not None and x.msgstr else en)
        if not b['testi']:
            sys.exit('%s: %s:%d-%d senza TEXT' % (p['id'], l.rel, b['se'], b['fine']))
        if mancano:
            avvisi.append('%s: %d testi su %d di %s:%d-%d non sono ancora tradotti in dialoghi.po: battuta in sospeso'
                          % (p['id'], mancano, len(b['testi']), l.rel, b['se'], b['fine']))
            v['battuta'] = None
        else:
            v['battuta'] = pulisci(' '.join(pezzi))
        if p.get('sempre'):
            v['sempre'] = True
        if p.get('solo_se'):
            v['solo_se'] = p['solo_se']
            v['alternativa'] = p['alternativa']
        if p['tipo'] == 'karma':
            soglia = re.match(r'^20 VAR d3:(\d+) LT$', norma(b['cond']))
            if not soglia:
                sys.exit('%s: %s:%d non e\' una condizione sul karma: %s' % (p['id'], l.rel, b['se'], b['cond']))
            v['soglia'] = int(soglia.group(1))
            if v['soglia'] != SOGLIA[p['id']]:
                avvisi.append('%s: soglia %d nel listato, %d nel piano (D14 a)' % (p['id'], v['soglia'], SOGLIA[p['id']]))
            if not b['rispegne'] or b['rispegne'][0] is None:
                sys.exit('%s: %s non spegne il bit %d quando il karma risale (D14 a)' % (p['id'], l.rel, p['bit']))
            v['si_rispegne'] = b['rispegne'][0]
            if v['si_rispegne'] != v['soglia'] + 10:
                avvisi.append('%s: il bit si rispegne a %d, la revisione vuole %d (§3.3, D14 a)'
                              % (p['id'], v['si_rispegne'], v['soglia'] + 10))
        elif b['rispegne']:
            sys.exit('%s: %s:%d spegne il bit %d, ma non e\' una reazione al karma' % (p['id'], l.rel, b['rispegne'][1], p['bit']))
        come = ('che lo salta col bit «già detto» acceso, IF :%d con il resto della condizione' % b['se_blocco']
                if b['diviso'] else 'condizione e guardia «già detto»' if b['guardia'] else 'condizione, detta sempre')
        f = '%s:%d-%d (IF %s; SETF %d a :%d%s)' % (l.rel, b['se'], b['fine'], come, p['bit'], b['setf'],
                                                 '; %s' % b['uscita'] if b['uscita'] else '')
        if p['tipo'] == 'karma':
            f += '; :%d-%d CLEARF %d col karma a %d o piu\'' % (b['rispegne'][1] - 1, b['rispegne'][1], p['bit'],
                                                                v['si_rispegne'])
        v['fonte'] = f
        fonti_setf[p['id']] = '%s:%d' % (l.rel, b['setf'])
        v['_blocco'] = (l, b)
        uscite.append(v)
    if elenco is not None:
        for k in elenco:
            if k not in PER_ID:
                sys.exit('elenco dei dialoghi: %s non e\' nel piano (§3.3): servono argomento, riga di diario e riassunto' % k)
    return uscite, fonti_setf


def traguardi(rr, fonti_setf):
    fuori, saltati = [], []
    for t in TRAGUARDI:
        chi = [r for r in rr if t['chi'](r)]
        gruppi = {}           # (PNG, bit) -> le reazioni su quel bit (R09 e R10 ne hanno uno solo)
        for r in chi:
            gruppi.setdefault((r['npc'], r['bit']), []).append(r['id'])
        if not gruppi:
            saltati.append(t['id'])
            continue
        flag = [{'tipo': 'flag', 'npc': n, 'bit': b} for n, b in gruppi]
        cond = flag[0] if len(flag) == 1 else {'tipo': t['tipo'], 'di': flag}
        # una citazione per ogni SETF (R09 e R10 accendono lo stesso bit da due righe diverse)
        fonte = '; '.join('%s (%s: SETF %d)' % (fonti_setf[i], i, b) for (n, b), ids in gruppi.items() for i in ids)
        fasi = ' e '.join(sorted({FASE[r['lotto']] for r in chi}))
        fuori.append({'id': t['id'], 'titolo': t['titolo'], 'descrizione': t['descrizione'], 'categoria': t['categoria'],
                      'segreto': t['segreto'], 'condizione': cond,
                      'fonte': fonte + '; mappa/web/dati/reazioni.json (%s, %s)' % (fasi, ', '.join(r['id'] for r in chi))})
    return fuori, saltati


def rune_di_r01(r01):
    """Le rune che R01 conta, lette dalla condizione vera del listato (§3.3, D16 a): le cinque che devono essere nella
    compagnia e le tre che valgono anche se le custodisce chi le ha date o riprese (Compassione: bit 6 di Ariana;
    Sacrificio: bit 6 di Selganor; Onore: bit 4 di Whitsaber), scritte col solo bit o con «nella compagnia oppure il
    bit». Si ferma se la condizione non e' questa: l'indizio di otto_rune la racconta."""
    c = norma(r01['_blocco'][1]['cond'])
    oppure = {int(o): (int(n), int(b)) for o, n, b in
              re.findall(r'd3:(\d+) d3:0 OBJINPARTY d4:32769 NE d3:(\d+) d3:(\d+) FLAG LOR', c)}
    tolte = re.sub(r'd3:\d+ d3:0 OBJINPARTY d4:32769 NE d3:\d+ d3:\d+ FLAG LOR', '', c)
    sole = sorted(int(x) for x in re.findall(r'd3:(\d+) d3:0 OBJINPARTY d4:32769 NE', tolte))
    bit = {(int(n), int(b)) for n, b in re.findall(r'd3:(\d+) d3:(\d+) FLAG', tolte)} - {(235, 1)}
    custodi = {243: (13, 6), 246: (64, 6), 247: (76, 4)}
    ok = sole == [242, 244, 245, 248, 249] and all(oppure.get(o) == nb or (nb in bit and o not in oppure)
                                                    for o, nb in custodi.items()) \
        and set(oppure) <= set(custodi) and bit <= set(custodi.values())
    if not ok:
        sys.exit('R01: la condizione di %s:%d non e\' quella del piano (nella compagnia %s, oppure %s, bit %s)' % (
            r01['_blocco'][0].rel, r01['_blocco'][1]['se'], sole, oppure, sorted(bit)))
    return c


FRASE_R01 = (" Lord British, però, vorrà vederle: portategli nella compagnia le rune dell'Onestà, del Valore, della "
             "Giustizia, della Spiritualità e dell'Umiltà; quelle della Compassione, del Sacrificio e dell'Onore le conta "
             "anche se sono tornate a chi le custodisce.")
SEGNO_FONTE = '(F6.2, R01:'


def indizi(ind, rr):
    """missione_avatar/otto_rune: l'indizio esplicito dice che Lord British vorra' vederle (D16 a), se R01 c'e'. Si parte
    dall'indizio di oggi senza cio' che questo script vi aveva aggiunto (dati_f61.py, se rilanciato, lo riscrive dal suo
    testo di partenza: poi si rilancia questo), quindi rilanciare da' sempre lo stesso."""
    v = json.loads(json.dumps(ind['missione_avatar/otto_rune']))
    i = v['indizi'][2].find(FRASE_R01[:40])
    if i >= 0:
        v['indizi'][2] = v['indizi'][2][:i]
    j = v['fonte'].find(SEGNO_FONTE)
    if j >= 0:
        v['fonte'] = v['fonte'][:v['fonte'].rfind('; ', 0, j)]
    prima = json.load(open(os.path.join(PRIMA, 'indizi.json'), encoding='utf-8'))['missione_avatar/otto_rune']
    if v['indizi'][:2] != prima['indizi'][:2] or not v['indizi'][2].startswith(prima['indizi'][2][:200]):
        avvisi.append('missione_avatar/otto_rune: l\'indizio di oggi non e\' piu\' quello di prima della F6.2 (prima/)')
    r01 = next((r for r in rr if r['id'] == 'R01'), None)
    if r01:
        rune_di_r01(r01)
        l, b = r01['_blocco']
        v['indizi'][2] += FRASE_R01
        v['fonte'] += '; %s:%d-%d %s le rune nella compagnia, i bit 6 di Ariana e di Selganor, l\'Onore anche dal bit 4 di ' \
                      'Whitsaber)' % (l.rel, b['se'], b['setf'], SEGNO_FONTE)
    fuori = dict(ind)
    fuori['missione_avatar/otto_rune'] = v
    return fuori


def applica_catalogo(cat, tt):
    ids = {t['id'] for t in TRAGUARDI}
    tr = [t for t in cat['traguardi'] if t['id'] not in ids]
    i = next(k for k, t in enumerate(tr) if t['id'] == 'in_buone_mani') + 1
    cat['traguardi'] = tr[:i] + tt + tr[i:]
    return cat


def controlla_passi(cat, rr):
    passi = {'%s/%s' % (q['id'], p['id']) for q in cat['quest'] for p in q['passi']}
    missioni = {q['id'] for q in cat['quest']}
    for r in rr:
        if r['passo'] and r['passo'] not in passi:
            sys.exit('%s: il passo %s non e\' nel catalogo' % (r['id'], r['passo']))
        if r.get('missione') and r['missione'] not in missioni:
            sys.exit('%s: la missione %s non e\' nel catalogo' % (r['id'], r['missione']))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--scrivi', action='store_true', help='scrive reazioni.json, catalogo.json e indizi.json')
    ap.add_argument('--mod', default=os.path.join(PROGETTO, 'mod', 'converse'), help='i listati da leggere')
    ap.add_argument('--web', default=os.path.join(PROGETTO, 'mappa', 'web'), help='il sito (scrive in dati/)')
    ap.add_argument('--po', default=os.path.join(PROGETTO, 'traduzione', 'dialoghi.po'))
    ap.add_argument('--elenco', nargs='*', default=ELENCHI,
                    help='gli elenchi degli agenti dei dialoghi (quelli che ci sono, uniti; di serie F6.2 e F6.3)')
    a = ap.parse_args()
    dati = os.path.join(a.web, 'dati')
    po = u6po.read(a.po)
    album = json.load(open(os.path.join(dati, 'album.json'), encoding='utf-8'))
    elenco = leggi_elenco(a.elenco)
    print('elenchi dei dialoghi: %s' % ('%d reazioni (%s)' % (len(elenco), ', '.join(
        os.path.relpath(x, PROGETTO) for x in a.elenco if os.path.exists(x))) if elenco is not None
        else 'non ce n\'e\' ancora: valgono i listati'))
    rr, fonti_setf = reazioni(a.mod, po, album, elenco)
    cat = json.load(open(os.path.join(dati, 'catalogo.json'), encoding='utf-8'))
    controlla_passi(cat, rr)
    tt, saltati = traguardi(rr, fonti_setf)
    ind = indizi(json.load(open(os.path.join(dati, 'indizi.json'), encoding='utf-8')), rr)
    cat = applica_catalogo(cat, tt)
    voci = []
    for r in rr:
        r.pop('_blocco')
        voci.append(r)
    coppie = sorted({(r['npc'], r['bit']) for r in voci})
    uscita = {'versione': 1,
              'nota': "Il mondo si accorge di te (mappa/studio/PROGETTO_F6.md §3.3, D12-D19): il lotto R1 dalla F6.2, "
                      "R2 e R3 dalla F6.3. Una reazione e' sentita "
                      "quando il suo bit «già detto» si accende (il cronista la scrive nel diario); 'solo_se' distingue "
                      "due reazioni sullo stesso bit; 'si_rispegne' e' il karma a cui il bit si spegne di nuovo. "
                      "Lo scrive mappa/studio/_lavoro/f6/prove/f62/sito/dati_f62.py dai listati di mod/converse.",
              'voci': len(coppie),
              'reazioni': voci}
    for r in voci:
        print('%s %-14s %d/%d %-9s %s' % (r['id'], r['nome'], r['npc'], r['bit'], r['tipo'], r['fonte']))
    for t in tt:
        print('traguardo %s: %s' % (t['id'], json.dumps(t['condizione'])))
    for s in saltati:
        print('traguardo %s: nessuna sua reazione nei listati (o negli elenchi dei dialoghi), non si scrive' % s)
    print('indizio otto_rune: %s' % ('con «Lord British vorrà vederle»' if any(r['id'] == 'R01' for r in voci)
                                     else 'come prima (R01 non c\'e\' ancora)'))
    print('%d reazioni, %d voci (coppie PNG/bit diverse)' % (len(voci), len(coppie)))
    for x in avvisi:
        print('AVVISO: ' + x)
    testi = {'reazioni.json': json.dumps(uscita, ensure_ascii=False, indent=1) + '\n',
             'catalogo.json': json.dumps(cat, ensure_ascii=False, indent=1),          # senza a capo in fondo
             'indizi.json': json.dumps(ind, ensure_ascii=False, indent=1) + '\n'}
    for nome, t in testi.items():
        p = os.path.join(dati, nome)
        uguale = os.path.exists(p) and open(p, encoding='utf-8').read() == t
        print('%s: %s' % (nome, 'gia\' cosi\'' if uguale else 'scritto' if a.scrivi else 'da scrivere'))
        if a.scrivi and not uguale:
            tmp = p + '.tmp'
            with open(tmp, 'w', encoding='utf-8') as f:
                f.write(t)
            os.replace(tmp, p)
    return 0


if __name__ == '__main__':
    sys.exit(main())
