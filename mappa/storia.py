"""La storia della partita (onda 4, sessione STORIA, 23/12/2026): i capitoli della trama e i due file per il motore.

- **I capitoli della storia** (Capitoli). La trama principale in nove capitoli (web/dati/capitoli.json), che si chiudono
  quando la loro condizione ('chiude') e' vera, in qualunque ordine. Un capitolo chiuso e' una riga del diario e basta:
  tipo 'capitolo', testo «Si chiude un capitolo: Le otto rune.», rif 'le_otto_rune/col_permesso,con_sherry', cioe' l'id e
  gli id delle strade prese ('se' delle varianti del racconto). Una strada si guarda nel momento di cui parla ('quando': un
  passo, o la chiusura del capitolo), con le date dei passi e a tre valori: vera, falsa, o non si sa (strade(), Momento), e
  allora quella scelta si tace. Una partita di prima dei capitoli li riceve all'avvio, nell'ordine in cui si sono chiusi
  (dal_passato()), anche se e' finita e non la si gioca piu'. Il racconto e l'epigrafe li
  prende dai dati chi li mostra (inc/api_diario.php), cosi' un ritocco ai testi vale anche per i capitoli gia' chiusi.
  Stando fra le righe, un capitolo segue da solo unioni, divisioni e rami: le righe di un tratto abbandonato sono annullate
  (eventi.annullata), il capitolo si riapre, e se quel tratto torna nella storia torna chiuso com'era (rivedi()).
  Non vanno confusi con i capitoli del Diario del sito, che dividono la cronaca per sessione o per giorno: la storia fa da
  cornice, le sessioni stanno dentro.
- **«L'ultima volta…»** (UltimaVolta): privato/ultima_volta.txt, un blocco per salvataggio (dove eravate, che cosa avevate
  appena fatto, che cosa fare), che il motore mostra dopo un caricamento. Formato: studio/TELEMETRIA.md §11.
- **Il taccuino delle parole** (Taccuino): privato/taccuino_parole.txt, per ogni persona con cui si e' parlato le parole
  chieste e quelle da chiedere. Formato: studio/TELEMETRIA.md §12.

Il cronista (Cronista, cronista.py) crea le tre classi e le chiama: Capitoli.valuta() a ogni stato, nella sua transazione,
fra i passi e i traguardi (un traguardo puo' chiedere i capitoli: tipo 'capitoli'); Capitoli.rivedi() quando cambia l'albero
dei rami; i due file a ogni giro, dopo il diario in gioco. Un errore dei due file non ferma mai la cronaca: si dice una
volta e si riprova al giro dopo."""
import json
import os
import re
import sqlite3
import stat
import sys
import time

import diario_extra
import registro
from telemetria import frase, minuti_del_gioco

ID = re.compile(r'^[a-z0-9_]+$')
TIPO = 'capitolo'                 # il tipo delle righe del diario
TESTO = 'Si chiude un capitolo: %s'
# le condizioni che valgono solo per lo stato di adesso: di un capitolo gia' chiuso prima che il diario lo guardasse non si sa
# se allora fossero vere, e quella parte del racconto si tace
MOMENTANEE = {'compagnia', 'karma_min', 'karma_max', 'livello', 'luogo', 'veicolo', 'cavalca', 'alcol', 'timer', 'oggetto',
              'oggetti', 'quantita', 'pietra_posata'}
SEMPRE = 'sempre'                 # 'quando' di una strada: un fatto che non dipende dal momento
ORA = '~'                         # adesso: dopo ogni istante scritto nella cronaca


def nodi(c):
    """La condizione e tutte le sue sotto-condizioni."""
    if isinstance(c, dict):
        yield c
        di = c.get('di')
        for x in di if isinstance(di, list) else [di]:
            yield from nodi(x)


def leggi_capitoli(percorso, difetto):
    """I capitoli di web/dati/capitoli.json che il cronista sa valutare: [] se il file manca (un sito di prima dell'onda 4);
    una voce storta si dice e si salta. difetto(condizione) dice che cosa non va in una condizione (difetto_condizione())."""
    if not os.path.exists(percorso):
        return []
    try:
        with open(percorso, encoding='utf-8') as f:
            voci = json.load(f)['capitoli']
        assert isinstance(voci, list)
    except (OSError, ValueError, KeyError, TypeError, AssertionError) as e:
        print('cronista: capitoli.json non si legge (%s): niente capitoli della storia' % e, file=sys.stderr)
        return []
    fuori, ids = [], set()
    for c in voci:
        guasto = None
        if not isinstance(c, dict) or not isinstance(c.get('id'), str) or not ID.match(c['id']) or c['id'] in ids:
            guasto = 'senza id, o con un id ripetuto'
        elif not isinstance(c.get('titolo'), str) or not c['titolo'].strip():
            guasto = 'senza titolo'
        else:
            guasto = difetto(c.get('chiude'))
        if guasto:
            print('cronista: capitoli.json: un capitolo si salta (%s): %.80r' % (guasto, c), file=sys.stderr)
            continue
        ids.add(c['id'])
        scelte = []
        for pezzo in c.get('racconto') if isinstance(c.get('racconto'), list) else []:
            if not isinstance(pezzo, list):
                continue
            strade = []
            for v in pezzo:
                d = None if not isinstance(v, dict) or 'se' not in v else difetto(v['se'])
                if not isinstance(v, dict) or not isinstance(v.get('id'), str) or not ID.match(v['id']) or d:
                    print('cronista: capitoli.json: una strada del capitolo %s si salta (%s): %.80r'
                          % (c['id'], d or 'senza id', v), file=sys.stderr)
                    continue
                quando = v.get('quando')
                strade.append({'id': v['id'], 'se': v.get('se'), 'quando': quando if isinstance(quando, str) else None})
            if strade:
                scelte.append(strade)
        fuori.append({'id': c['id'], 'titolo': c['titolo'].strip(), 'chiude': c['chiude'], 'scelte': scelte,
                      'traguardo': c['traguardo'] if isinstance(c.get('traguardo'), str) else None})
    return fuori


def romano(n):
    """Il numero di un capitolo: 1 -> 'I', 9 -> 'IX' (i capitoli sono meno di quaranta)."""
    fuori = ''
    for v, r in ((10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        fuori += r * (n // v)
        n %= v
    return fuori


def capitolo_del_rif(rif):
    """L'id del capitolo di una riga ('le_otto_rune/col_permesso' -> 'le_otto_rune')."""
    return rif.split('/')[0] if isinstance(rif, str) else None


class Momento:
    """Quando un capitolo si e' chiuso, o quando si e' compiuto il passo di cui una strada parla. quando: (istante reale, id
    della riga del diario); gia: il diario l'ha trovato gia' compiuto, e di quando sia successo davvero non si sa niente.
    stato: lo stato di quel momento, se c'e' (il capitolo si chiude adesso); membri: la compagnia di allora, se una
    fotografia la dice. passo: il momento e' quello di un passo, e un passo «escluso» vuol dire «non ancora fatto»."""

    def __init__(self, quando, gia, stato=None, membri=None, passo=False):
        self.quando, self.gia, self.stato, self.membri, self.passo = quando, bool(gia), stato, membri, passo


class Capitoli:
    """I capitoli della storia per il cronista cr. chiusi: gli id dei capitoli chiusi della partita corrente, dalle sue
    righe 'capitolo' non annullate. quale_testo e' testo_del_passo() del cronista."""

    def __init__(self, cr, capitoli, gia, quale_testo=None):
        self.cr, self.capitoli = cr, capitoli
        self.per_id = {c['id']: c for c in capitoli}
        self.gia, self.quale_testo = gia, quale_testo
        self.chiusi, self.guasti = set(), set()

    def leggi(self):
        """Dal database, quando la partita diventa la corrente o i suoi rami sono cambiati (Cronista.leggi_fatti())."""
        self.chiusi = self.chiusi_di(self.cr.partita)

    def chiusi_di(self, pid):
        return {capitolo_del_rif(r) for r, in self.cr.db.execute(
            "SELECT rif FROM eventi WHERE partita=? AND tipo='capitolo' AND annullata=0", (pid,))} - {None}

    def vera(self, c, cond, s):
        """vero() del cronista, protetta come valuta_passo(): una condizione che solleva un errore si dice una volta."""
        if c['id'] in self.guasti:
            return False
        try:
            return self.cr.vero(cond, s)
        except Exception as e:
            self.guasti.add(c['id'])
            print('cronista: una condizione del capitolo %s non si valuta (%s: %s): lo salto' % (c['id'], type(e).__name__, e),
                  file=sys.stderr)
            return False

    # Che cosa si puo' dire di allora (revisione dell'onda 4, 23/12/2026). Un fatto che i dati non provano non si racconta: le
    # strade si valutano a tre valori (True, False, None = non si sa), nel momento di cui parlano, con le date dei passi.
    def passi_di(self, pid):
        """{'missione/passo': {'fatto': (quando, gia) o None, 'escluso': (quando, gia) o None}} dei passi registrati della
        partita: quando = (istante, id della riga). Un passo prima escluso e poi compiuto li ha tutti e due. Un passo senza
        la sua riga nel diario vale come gia' compiuto: non si sa quando."""
        righe, voci = {}, {}
        for q in self.cr.catalogo.get('quest', []):
            for pa in q.get('passi', []):
                voci['%s/%s' % (q['id'], pa['id'])] = (q, pa)
        for eid, rif, reale, testo in self.cr.db.execute(
                "SELECT id, rif, reale, testo FROM eventi WHERE partita=? AND tipo='quest' AND annullata=0 ORDER BY id", (pid,)):
            if rif in voci:
                quale = self.quale_testo(*voci[rif], testo or '') if self.quale_testo else 'testo'
                righe.setdefault((rif, quale == 'escluso_testo'), []).append((reale or '', eid, self.gia in (testo or '')))
        fuori = {}
        for quest, passo, reale, escluso in self.cr.db.execute('SELECT quest, passo, reale, escluso FROM passi WHERE partita=?',
                                                               (pid,)):
            chiave = '%s/%s' % (quest, passo)
            sue = righe.get((chiave, bool(escluso)), [])
            r = next((r for r in sue if r[0] >= (reale or '')), sue[-1] if sue else (reale or '', 0, True))
            v = fuori[chiave] = {'fatto': None, 'escluso': None}
            v['escluso' if escluso else 'fatto'] = ((reale or '', r[1]), r[2])
            prima = righe.get((chiave, True), [])
            if not escluso and prima and prima[0][:2] <= (reale or '', r[1]):
                v['escluso'] = (prima[0][:2], prima[0][2])
        return fuori

    def compiuta(self, cond, passi):
        """(quando, gia) in cui 'chiude' e' diventata vera, dai soli passi registrati: None se non lo e', o se guarda altro.
        Di due cose dello stesso istante vale quella di cui non si sa quando."""
        t, di = cond.get('tipo'), cond.get('di')
        if t == 'passo':
            v = passi.get(cond.get('id'))
            return v and v['escluso' if cond.get('escluso') else 'fatto']
        if t == 'missione':
            di = [passi.get('%s/%s' % (cond.get('id'), pa)) for pa in self.cr.missioni.get(cond.get('id')) or []]
            tutti = [min(x for x in (v['fatto'], v['escluso']) if x) if v else None for v in di]
            return max(tutti, key=lambda x: (x[0][0], x[1], x[0][1])) if tutti and all(tutti) else None
        if t in ('tutte', 'una') and isinstance(di, list):
            tutti = [self.compiuta(x, passi) for x in di]
            if t == 'una':
                return min((x for x in tutti if x), default=None)
            return max(tutti, key=lambda x: (x[0][0], x[1], x[0][1])) if tutti and all(tutti) else None
        return None

    def fatto_allora(self, chiave, passi, m):
        """Il passo era gia' compiuto nel momento m? None se non si sa: il momento, o il passo, il diario non l'ha visto."""
        v = passi.get(chiave)
        fatto = v and v['fatto']
        if m is None:
            return bool(fatto)
        if m.gia:
            # cio' che non e' vero nemmeno adesso non lo era allora, se e' di quelle cose che non tornano indietro
            q, _, pa = chiave.partition('/')
            cond = next((x['condizione'] for y in self.cr.catalogo.get('quest', []) if y['id'] == q for x in y['passi']
                         if x['id'] == pa), None)
            ferma = cond is not None and not any(n.get('tipo') in MOMENTANEE for n in nodi(cond))
            return False if ferma and (not fatto or fatto[0] > m.quando and not fatto[1]) else None
        if not fatto:
            return False
        return True if fatto[0] <= m.quando else None if fatto[1] else False

    def allora(self, cond, passi, m, s):
        """La condizione di una strada nel momento m (None: non dipende dal momento), a tre valori. s e' lo stato di adesso, o
        None quando si guarda una partita ferma."""
        t = cond.get('tipo')
        if t in ('tutte', 'una'):
            v = [self.allora(x, passi, m, s) for x in cond['di']]
            decide = t == 'una'
            return decide if decide in v else None if None in v else not decide
        if t == 'non':
            v = self.allora(cond['di'], passi, m, s)
            return None if v is None else not v
        if t == 'passo':
            fatto = self.fatto_allora(cond['id'], passi, m)
            if not cond.get('escluso'):
                return fatto
            escluso = (passi.get(cond['id']) or {}).get('escluso')
            if not escluso or fatto is not False:
                return False if fatto or not escluso else None
            if m is None or m.passo:             # quando si e' compiuto quel passo, questo non era fatto: basta
                return True
            if m.gia:
                return None
            return True if escluso[0] <= m.quando else None if escluso[1] else False
        if t == 'compagnia' and m and m.membri:
            return cond['npc'] in m.membri
        if s is None or m is None:
            return None
        v = self.cr.vero(cond, s)
        if not v and self.cr.incerta(cond, False):
            return None
        if m.stato is not None:
            return v
        # adesso, non allora: un conteggio cresce soltanto, e quello che non c'e' adesso allora non c'era
        return False if t == 'conteggio' and not v else None

    def strade(self, c, passi, m, s):
        """Gli id delle strade prese: di ogni scelta la prima vera nel suo momento, che e' la chiusura del capitolo (m) o
        quello che dice 'quando': il passo di cui parla («senza l'aiuto di Sherry» guarda quando avete avuto la runa), o
        'sempre'. Se di una strada non si sa, la scelta si tace: quelle dopo valgono solo quando lei e' falsa."""
        prese = []
        for scelta in c['scelte']:
            for v in scelta:
                quando, suo = v.get('quando'), m
                if quando:
                    fatto = quando != SEMPRE and (passi.get(quando) or {}).get('fatto')
                    suo = Momento(*fatto, passo=True) if fatto else None
                esito = True if v['se'] is None else self.allora(v['se'], passi, suo, s)
                if esito:
                    prese.append(v['id'])
                if esito is not False:
                    break
        return prese

    def rif(self, c, passi, m, s):
        """Il rif della riga: id del capitolo e strade prese. Una strada che non si lascia valutare si dice, e si tacciono
        tutte: il capitolo si chiude lo stesso."""
        try:
            prese = self.strade(c, passi, m, s)
        except Exception as e:
            print('cronista: le strade del capitolo %s non si valutano (%s: %s): le taccio' % (c['id'], type(e).__name__, e),
                  file=sys.stderr)
            prese = []
        return c['id'] + ('/' + ','.join(prese) if prese else '')

    def compagnia_del_finale(self, c, mem):
        """I membri della compagnia nella fotografia del finale ('finale_stato'), per il capitolo che il finale chiude."""
        foto = mem.get('finale_stato')
        if isinstance(foto, dict) and isinstance(foto.get('membri'), list) \
                and any(n.get('id') == 'missione_avatar/finale' for n in nodi(c['chiude'])):
            return foto['membri']
        return None

    def dal_passato(self, pid, mem):
        """All'avvio (completa_partite()): i capitoli che una partita di prima dell'onda 4, o di prima di un capitolo nuovo, ha
        gia' chiuso, dai suoi soli passi; cosi' anche una partita finita, che non si gioca piu', ha la sua storia. Le righe
        sono «gia' compiuto», nell'ordine in cui i capitoli si sono chiusi. Restituisce gli id guardati."""
        guardati = [c for c in self.capitoli if c['id'] not in ((mem.get('valutati') or {}).get('capitoli') or [])]
        if not guardati:
            return []
        passi, chiusi, trovati = self.passi_di(pid), self.chiusi_di(pid), []
        for n, c in enumerate(guardati):
            quando = self.compiuta(c['chiude'], passi) if c['id'] not in chiusi else None
            if quando:
                trovati.append((quando[0], n, c, Momento(*quando, membri=self.compagnia_del_finale(c, mem))))
        for _q, _n, c, m in sorted(trovati, key=lambda x: x[:2]):
            self.cr.evento(mem.get('prec'), TIPO, frase(TESTO % c['titolo'] + self.gia), self.rif(c, passi, m, None),
                           partita=pid)
        return [c['id'] for c in guardati]

    def valuta(self, s, gia, mai):
        """A ogni stato, dopo i passi e prima dei traguardi (valuta_catalogo()): i capitoli che si chiudono adesso. gia e' il
        segno «gia' compiuto» del campione, mai i capitoli che la partita non ha mai valutato. Un capitolo e' «gia' compiuto»
        anche quando lo e' il passo che lo chiude (un passo arrivato con un catalogo nuovo)."""
        for c in self.capitoli:
            if c['id'] in self.chiusi or not self.vera(c, c['chiude'], s):
                continue
            passi = self.passi_di(self.cr.partita)
            quando = self.compiuta(c['chiude'], passi)
            segno = self.gia if gia or c['id'] in mai or quando and quando[1] else ''
            if segno:
                m = Momento(*(quando or (('', 0), True)), membri=self.compagnia_del_finale(c, self.cr.mem))
            else:
                m = Momento((ORA, 0), False, stato=s)
            self.cr.evento(s, TIPO, frase(TESTO % c['titolo'] + segno), self.rif(c, passi, m, s))
            self.chiusi.add(c['id'])

    def rivedi(self, pid, segno, s, congelato):
        """Quando l'albero dei rami e' cambiato (rivedi_annullate(), che poi non tocca piu' queste righe): segno(mondo, gioco,
        reale) dice se una riga sta in un tratto abbandonato, s e' lo stato di adesso (None se pid non e' la corrente),
        congelato l'istante del finale. Per ogni capitolo vale una riga sola:
          - la prima scritta nella storia di adesso; una riga «gia' compiuto» scritta nel frattempo da un caricamento cede il
            posto a quella che torna, e se ne va (non se il giocatore l'ha annotata: allora resta, annullata);
          - se nessuna sta nella storia, l'ultima, purche' il capitolo sia ancora vero nel mondo di adesso (le otto rune
            avute sono ancora nella memoria, il salvataggio aveva gia' la profezia letta).
        Restituisce quante righe sono cambiate."""
        cr, per = self.cr, {}
        for eid, rif, testo, reale, gioco, mondo, ann in cr.db.execute(
                "SELECT id, rif, testo, reale, gioco, mondo, annullata FROM eventi WHERE partita=? AND tipo='capitolo' "
                "ORDER BY id", (pid,)).fetchall():
            fermo = congelato is not None and reale <= congelato
            per.setdefault(capitolo_del_rif(rif), []).append(
                {'id': eid, 'gia': self.gia in testo, 'fuori': ann if fermo else segno(mondo, gioco, reale), 'fermo': fermo,
                 'ann': ann})
        cambiate, via = 0, []
        for cid, righe in per.items():
            c, valide = self.per_id.get(cid), [r for r in righe if not r['fuori']]
            resta = next((r for r in valide if not r['gia']), valide[0] if valide else None)
            if resta is None and s is not None and c and self.vera(c, c['chiude'], s):
                resta = righe[-1]
            for r in righe:
                if r is resta or r['fermo']:
                    nuovo = r['ann'] if r is not resta else 0
                elif r['gia'] and resta is not None:
                    via.append(r['id'])
                    nuovo = 1
                else:
                    # due chiusure vere nella stessa storia (due partite unite): le righe restano, il capitolo e' uno
                    nuovo = 1 if r['fuori'] else 0
                if nuovo != r['ann']:
                    cr.db.execute('UPDATE eventi SET annullata=? WHERE id=?', (nuovo, r['id']))
                    cambiate += 1
        if via:
            try:
                annotate = cr.righe_annotate()
            except Exception:                 # non si sa quali righe sono annotate: restano, annullate
                return cambiate
            cr.db.executemany('DELETE FROM eventi WHERE id=?', [(e,) for e in via if e not in annotate])
            cambiate += len(via)
        return cambiate


def capitoli_chiusi(cr, pid):
    """Gli id dei capitoli chiusi della partita, nell'ordine in cui si sono chiusi."""
    fuori = []
    for rif, in cr.db.execute("SELECT rif FROM eventi WHERE partita=? AND tipo='capitolo' AND annullata=0 ORDER BY id", (pid,)):
        c = capitolo_del_rif(rif)
        if c in cr.capitoli.per_id and c not in fuori:
            fuori.append(c)
    return fuori


# ----- i file per il motore ----------------------------------------------------------------------------------------------
class FilePerIlMotore:
    """Un file di testo in privato/ che il motore legge, con le regole del diario in gioco (TELEMETRIA.md §9.1-9.3):
    ISO-8859-1, 640, scrittura atomica, riscritto solo se cambia. Chi ne deriva dice nome e testo()."""
    nome = None
    massimo = 1 << 20

    def __init__(self, cr):
        self.cr = cr
        self.scritto, self.firma, self.letto = None, None, False
        self.chiave = None
        self.detti = set()

    def dimentica(self):
        """Dopo un giro scartato (Cronista.ricomincia())."""
        self.chiave = None

    def di(self, messaggio):
        if messaggio not in self.detti:
            self.detti.add(messaggio)
            print('cronista: %s: %s' % (self.nome, messaggio), file=sys.stderr)

    def giro(self):
        try:
            self.aggiorna()
        except Exception as e:
            try:
                if self.cr.db.in_transaction:
                    self.cr.db.rollback()
            except sqlite3.Error:
                pass
            self.chiave = None
            occupata = isinstance(e, sqlite3.OperationalError) and ('locked' in str(e) or 'busy' in str(e))
            self.di('cronaca occupata, si riprova al prossimo giro' if occupata else
                    'non aggiornato per ora (%s: %s)' % (type(e).__name__, e))

    def firma_file(self):
        try:
            st = os.lstat(os.path.join(self.cr.privato, self.nome))
        except OSError:
            return None
        return (st.st_ino, st.st_size, st.st_mtime_ns) if stat.S_ISREG(st.st_mode) else None

    def pubblica(self, testo):
        """Il testo nel file, se non e' gia' quello."""
        dati, firma = testo.encode('latin-1'), self.firma_file()
        if not self.letto:
            self.letto = True
            if firma is not None and firma[1] <= self.massimo:
                try:
                    fd = os.open(os.path.join(self.cr.privato, self.nome), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK |
                                 os.O_CLOEXEC)
                    with os.fdopen(fd, 'rb') as f:
                        self.scritto, self.firma = f.read(self.massimo + 1), firma
                except OSError:
                    pass
        if dati == self.scritto and firma is not None and firma == self.firma:
            return
        dfd = os.open(self.cr.privato, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
        try:
            tmp = '.%s.%d.tmp' % (self.nome, os.getpid())
            try:
                os.unlink(tmp, dir_fd=dfd)
            except FileNotFoundError:
                pass
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o640, dir_fd=dfd)
            try:
                with os.fdopen(fd, 'wb') as f:
                    os.fchmod(f.fileno(), 0o640)
                    f.write(dati)
                os.rename(tmp, self.nome, src_dir_fd=dfd, dst_dir_fd=dfd)
            except BaseException:
                try:
                    os.unlink(tmp, dir_fd=dfd)
                except OSError:
                    pass
                raise
            st = os.stat(self.nome, dir_fd=dfd, follow_symlinks=False)
        finally:
            os.close(dfd)
        self.scritto, self.firma = dati, (st.st_ino, st.st_size, st.st_mtime_ns)


# ----- «L'ultima volta...» -----------------------------------------------------------------------------------------------
MAX_VOLTE = 40             # i salvataggi ricordati (l'ultimo di ogni slot)
ASSESTA = 5                # secondi: un blocco appena composto si rifa' una volta, quando lo stato del salvataggio e' passato
RIGHE_DOVE, RIGHE_FATTO, RIGHE_FARE, RIGHE_VOLTA = 2, 5, 8, 11     # al piu', per parte e in tutto (FARE ha quel che resta)
FINESTRA_FATTO = 2 * 24 * 60    # minuti di gioco: oltre, non e' «appena fatto»
MAX_RIGHE_VOLTA = 60       # le righe del diario che si guardano indietro
# dove si e', detto come il motore nel nome del salvataggio (misc/places.cpp: TOWNS, CASTLE, NEAR_TILES; il banco li
# confronta): i rettangoli del castello di Lord British e delle quattordici citta' della mappa di stoffa (x0, y0, x1, y1:
# l'ultima colonna e l'ultima riga sono fuori), e le caselle entro cui si dice «vicino a». Solo per il ricordo: i luoghi
# visitati e i traguardi restano ai dischi di Cronista.luogo_vicino()
CASTELLO, VICINO = (280, 343, 331, 393), 48
AREE_CITTA = {'Yew': (170, 130, 275, 200), 'Empath Abbey': (75, 170, 175, 235), 'Minoc': (560, 55, 690, 130),
              'Britain': (255, 318, 405, 460), 'Cove': (530, 325, 590, 380), 'Skara Brae': (50, 460, 110, 550),
              'Paws': (345, 545, 425, 645), 'Trinsic': (385, 680, 450, 810), 'Lycaeum': (855, 385, 965, 450),
              'Moonglow': (880, 480, 950, 550), 'New Magincia': (715, 650, 765, 715), "Buc's Den": (525, 575, 610, 662),
              'Jhelom': (110, 835, 180, 920), "Serpent's Hold": (525, 915, 610, 985)}
# le ore del giorno come le direbbe chi racconta (dall'ora in poi)
FASI = ((0, 'di notte'), (5, "all'alba"), (7, 'di mattina'), (12, 'nel pomeriggio'), (18, 'di sera'), (22, 'di notte'))


def lontano_da(area, x, y):
    """Le caselle fra un punto e il bordo di un'area (x0, y0, x1, y1), 0 se ci sta dentro: distance_from() di places.cpp."""
    x0, y0, x1, y1 = area
    return max(x0 - x, x - x1 + 1, y0 - y, y - y1 + 1, 0)


class UltimaVolta(FilePerIlMotore):
    """privato/ultima_volta.txt. Un blocco si compone quando il registro porta un evento 'salvataggio', dal diario com'era
    in quel momento, e si ricorda nella memoria 'volte' della partita 0 (gli slot sono di ScummVM, non di una partita: una
    partita unita o divisa non li tocca): cosi' chi carica un salvataggio vecchio legge il suo passato, non il futuro che ha
    abbandonato. FARE e' ricordato per i tre livelli di spoiler: il file porta quello scelto nel sito."""
    nome = 'ultima_volta.txt'

    def __init__(self, cr, per_pergamena, a_capo, luogo_cantato, di_sotto):
        super().__init__(cr)
        self.di_sotto = di_sotto   # i luoghi in cui si arriva solo scendendo (cronista.LUOGHI_DI_SOTTO)
        self.per_pergamena, self.a_capo, self.luogo_cantato = per_pergamena, a_capo, luogo_cantato
        self.volte = None          # la memoria 'volte': {'fino': id di telemetria, 'voci': [...]}
        self.assesta = {}          # slot -> quando rifare il blocco (time.monotonic())

    def dimentica(self):
        super().dimentica()
        self.volte = None

    def aggiorna(self):
        db = self.cr.db
        if self.volte is None:
            v = self.cr.memoria_di(0, 'volte')
            self.volte = v if isinstance(v, dict) and isinstance(v.get('voci'), list) else {'fino': 0, 'voci': []}
        fino = self.volte.get('fino') or 0
        ultimo = db.execute("SELECT MAX(id) FROM telemetria WHERE tipo='salvataggio'").fetchone()[0] or 0
        adesso = time.monotonic()
        maturi = {k for k, t in self.assesta.items() if adesso >= t}
        if ultimo > fino or maturi:
            nuovi = {}
            for tid, partita, s, n, gm, x, y, z, ramo, dati, reale in db.execute(
                    "SELECT id, partita, s, n, gm, x, y, z, ramo, dati, reale FROM telemetria WHERE tipo='salvataggio' AND id>? "
                    'ORDER BY id DESC LIMIT 400', (fino,)):
                slot = registro.carica(dati, {}).get('slot')
                chiave = '%s' % slot if isinstance(slot, int) and not isinstance(slot, bool) else '%s/%d' % (s, n)
                if chiave not in nuovi and partita is not None and None not in (gm, x, y, z):
                    nuovi[chiave] = {'slot': chiave, 'partita': partita, 'mondo': '%s:%s' % (s, ramo), 'gm': gm, 'x': x, 'y': y,
                                     'z': z, 'reale': reale, 'id': tid}
            if ultimo > fino or any(v.get('slot') in maturi for v in self.volte['voci']):
                voci = [v for v in self.volte['voci'] if isinstance(v, dict) and v.get('slot') not in nuovi]
                for v in voci:
                    if v.get('slot') in maturi:
                        v.update(self.componi(v))
                for k, v in nuovi.items():
                    v.update(self.componi(v))
                    self.assesta[k] = adesso + ASSESTA
                voci += nuovi.values()
                voci.sort(key=lambda v: (v.get('reale') or '', v.get('id') or 0), reverse=True)
                self.volte = {'fino': max(ultimo, fino), 'voci': voci[:MAX_VOLTE]}
                self.cr.scrivi_memoria(0, {'volte': self.volte})
                db.commit()
            for k in maturi - set(nuovi):
                self.assesta.pop(k, None)
        livello = self.cr.diario.spoiler
        blocchi = []
        for v in self.volte['voci']:
            dove = v['dove'] if livello else v.get('dove_nessuno') or v['dove']
            righe = ['VOLTA %d %d %d %d' % (v['gm'], v['x'], v['y'], v['z']), 'DOVE'] + dove
            if v.get('fatto'):
                righe += ['FATTO'] + v['fatto']
            fare = (v.get('fare') or [[], [], []])[livello]
            if fare:
                righe += ['FARE'] + fare
            blocchi.append('\n'.join(righe) + '\n')
        if blocchi or self.firma_file() is not None:
            self.pubblica('\n'.join(blocchi))

    # ----- che cosa si racconta ---------------------------------------------------------------------------------------
    def righe(self, testo, massimo):
        """Il testo in righe da pergamena, o None se non sta in massimo righe."""
        r = self.a_capo(self.per_pergamena(testo))
        return r if len(r) <= massimo else None

    def prima(self, testi, massimo):
        """Il primo dei testi che sta in massimo righe, gia' mandato a capo; [] se nessuno."""
        for t in testi:
            r = self.righe(t, massimo) if t else None
            if r:
                return r
        return []

    def componi(self, v):
        """{dove, dove_nessuno, fatto, fare} del salvataggio v."""
        passato = self.passato(v)
        fatto = []
        for tipo, testo, rif, gm in passato:
            if v['gm'] - gm > FINESTRA_FATTO:
                break
            r = self.prima(self.fatto(tipo, testo, rif), RIGHE_FATTO)
            if r:
                fatto = r
                break
        # con «Nessuno» un luogo mai visitato sta sotto il velo della Mappa: non si nomina neanche qui
        mem = self.cr.mem if v['partita'] == self.cr.partita else None
        visti = (mem.get('luoghi') if mem else self.cr.memoria_di(v['partita'], 'luoghi')) or []
        dove, dove_nessuno = self.dove(v), self.dove(v, visti)
        return {'dove': dove, 'dove_nessuno': dove_nessuno, 'fatto': fatto,
                'fare': self.fare(v, passato, min(RIGHE_FARE, RIGHE_VOLTA - max(len(dove), len(dove_nessuno)) - len(fatto)))}

    def passato(self, v):
        """Le righe del diario che quel salvataggio ha dietro di se', dalla piu' recente: (tipo, testo, rif, gm). Lo stato del
        mondo arriva un attimo dopo il salvataggio: vale il minuto di gioco, e l'ora vera con qualche secondo di margine."""
        limite = registro.istante((registro.secondi(v['reale']) or time.time()) + ASSESTA)
        fuori = []
        for tipo, testo, rif, gioco in self.cr.db.execute(
                'SELECT tipo, testo, rif, gioco FROM eventi WHERE partita=? AND reale<=? AND (annullata=0 OR mondo=?) AND '
                "tipo IN ('quest','capitolo','oggetto','incontro','luogo','compagnia','gargoyle','finale') "
                'ORDER BY id DESC LIMIT ?', (v['partita'], limite, v['mondo'], MAX_RIGHE_VOLTA)):
            gm = minuti_del_gioco(gioco)
            if gm and gm <= v['gm'] and self.cr.capitoli.gia not in testo:
                fuori.append((tipo, testo, rif, gm))
        return fuori

    def dove(self, v, visti=None):
        """«Eravate a Britain, di sera.»: il luogo, e l'ora se ci sta. Una citta' e' la sua area, come nel nome del salvataggio
        (AREE_CITTA); gli altri luoghi sono il loro disco. Con visti (i luoghi visitati) «vicino a» dice solo quelli."""
        x, y, z = v['x'], v['y'], v['z']
        ora = v['gm'] // 60 % 24
        fase = [f for h, f in FASI if ora >= h][-1]
        disco = self.cr.luogo_vicino({'x': x, 'y': y, 'z': z})

        def distanza(l):
            area = AREE_CITTA.get(l['en'])
            return lontano_da(area, x, y) if area else ((l['x'] - x) ** 2 + (l['y'] - y) ** 2) ** 0.5
        if z == 0 and not lontano_da(CASTELLO, x, y):
            posto = 'a corte'
        elif disco and disco['en'] not in AREE_CITTA:
            posto = self.luogo_cantato(disco)[1]
        elif z == 5:
            posto = 'nella Terra dei Gargoyle'
        elif z:
            posto = 'nei sotterranei'
        else:
            fuori = [(distanza(l), i, l) for i, l in enumerate(self.cr.luoghi) if l['z'] == 0 and l['en'] not in self.di_sotto]
            quanto, _i, l = min((d for d in fuori if d[2]['en'] in AREE_CITTA and not d[0]), default=None) or min(
                (d for d in fuori if visti is None or d[2]['en'] in visti), default=(1e9, 0, None))
            arrivo = self.luogo_cantato(l)[1] if l else ''
            posto = arrivo if l and l['en'] in AREE_CITTA and not quanto else \
                'vicino ' + arrivo if quanto <= VICINO and arrivo.startswith('a') else 'in viaggio'
        return self.prima(('Eravate %s, %s.' % (posto, fase), 'Eravate %s.' % posto, 'Eravate in viaggio, %s.' % fase),
                          RIGHE_DOVE) or ['Eravate', 'in viaggio.']

    def fatto(self, tipo, testo, rif):
        """I modi di dire una riga del diario come «che cosa avevate appena fatto», dal migliore; [] se non e' una gesta."""
        cr, rif = self.cr, rif if isinstance(rif, str) else ''
        if tipo == 'quest':
            titolo, _, resto = testo.partition(': ')
            q = next((q for q in cr.catalogo.get('quest', []) if q['id'] == rif.split('/')[0]), None)
            if q and testo.startswith(q['titolo'] + ': '):
                titolo, resto = q['titolo'], testo[len(q['titolo']) + 2:]
            return [resto, 'Avete fatto un passo avanti in «%s».' % titolo, 'La missione: «%s».' % titolo]
        if tipo == 'capitolo':
            c = cr.capitoli.per_id.get(capitolo_del_rif(rif))
            return ['Avete chiuso il capitolo «%s».' % c['titolo']] if c else []
        if tipo == 'oggetto' and testo.startswith(('Ottenete: ', 'Ottieni: ')):
            return ['Avete trovato: %s.' % testo.split(': ', 1)[1].rstrip('.')]
        if tipo == 'incontro' and rif.isdigit() and cr.nome_png(int(rif)):
            return ['Avete conosciuto %s.' % cr.nome_png(int(rif))]
        if tipo == 'luogo' and 'per la prima volta' in testo and rif in cr.per_en:
            return ['Avete raggiunto %s.' % self.luogo_cantato(cr.per_en[rif])[0]]
        if tipo == 'compagnia' and testo.endswith(' si unisce alla compagnia.'):
            return ['%s viaggia con voi.' % testo[:-len(' si unisce alla compagnia.')]]
        if tipo == 'gargoyle':
            return ['Avete imparato la lingua dei gargoyle.']
        if tipo == 'finale':
            return ['Il Codex è tornato nel Vortice.']
        return []

    def fare(self, v, passato, massimo):
        """Che cosa fare, per i tre livelli di spoiler: il prossimo passo della missione a cui si era lavorato per ultima, se
        era ancora aperta, o della prima aperta. «Nessuno» ne dice solo il titolo, «Prudente» l'indizio vago, «Tutto» il
        passo; quello che non sta in massimo righe cede il posto al titolo."""
        limite = registro.istante((registro.secondi(v['reale']) or time.time()) + ASSESTA)
        fatti, esclusi = set(), set()
        for tabella in ('passi', 'passi_annullati'):
            for quest, passo, escluso, gioco in self.cr.db.execute(
                    'SELECT quest, passo, escluso, gioco FROM %s WHERE partita=? AND reale<=?%s'
                    % (tabella, '' if tabella == 'passi' else ' AND mondo=?'),
                    (v['partita'], limite) + (() if tabella == 'passi' else (v['mondo'],))):
                if (minuti_del_gioco(gioco) or 0) <= v['gm']:
                    fatti.add('%s/%s' % (quest, passo))
                    if escluso:
                        esclusi.add('%s/%s' % (quest, passo))
        aperte, _ = self.cr.diario.missioni(v['partita'], fatti, esclusi)
        if not aperte:
            return [[], [], []]
        ultime = [rif.split('/')[0] for tipo, _t, rif, _g in passato if tipo == 'quest' and isinstance(rif, str)]
        q, passo = next(((q, p) for u in ultime for q, p, _f, _n in aperte if q['id'] == u), aperte[0][:2])
        titolo = '«%s».' % q['titolo']
        vago = self.cr.diario.indizio('%s/%s' % (q['id'], passo['id']))
        da_fare = passo.get('da_fare') if isinstance(passo.get('da_fare'), str) else None
        return [self.prima(testi, massimo) for testi in ((titolo,), (vago, titolo), (da_fare, vago, titolo))]


# ----- il taccuino delle parole ------------------------------------------------------------------------------------------
ALTARI = range(192, 201)           # gli otto santuari e la Singolarita': ci si dice un mantra, non una domanda
COMMIATO = 'bye'                   # la parola chiave di ogni congedo nei copioni, anche tradotti («addi,arri,ciao,bye»)


def domande_di(righe):
    """Le parole scritte di testa propria che in una conversazione sono state una domanda con una risposta: le prime quattro
    lettere, senza accenti, come le guardano i copioni. Non lo sono il congedo ne' cio' che si risponde a una domanda del
    personaggio (il Compendio di Lord British: «I mietitori: di che cosa sono i resti?» «foresta»), cioe' la parola che viene
    subito dopo un suo testo che finisce con un punto interrogativo. Una vera domanda fatta in quel momento si perde (nei
    copioni e' il 7% delle risposte), ma solo se il gioco non ha evidenziato la parola."""
    fuori, chiesto = set(), False
    for r in righe if isinstance(righe, list) else []:
        if not isinstance(r, dict) or not isinstance(r.get('testo'), str):
            continue
        if r.get('chi') != 'avatar':
            chiesto = r['testo'].rstrip(' \n\t*"»\'').endswith('?')
            continue
        w, chiavi = registro.forma_parola(r.get('parola')), r.get('chiavi')
        if w and r.get('risposta') == 1 and isinstance(chiavi, str) and not chiesto:
            w, chiavi = registro.per_cercare(w), {registro.per_cercare(k.strip()) for k in chiavi.split(',')} - {'', '*'}
            if COMMIATO not in chiavi and any(w.startswith(k) for k in chiavi):
                fuori.add(w[:4])
        chiesto = False
    return fuori


class Taccuino(FilePerIlMotore):
    """privato/taccuino_parole.txt: per ogni persona con cui la partita in corso ha parlato, dall'ultima, le parole
    evidenziate e mai chieste ('-') e quelle chieste ('+'), nell'ordine in cui sono comparse. Le conta come la tabella
    parole_png (registro.parole_contate()), ma senza le conversazioni di un tratto abbandonato da un caricamento. Una parola
    che il gioco non ha evidenziato c'e' solo se e' stata una domanda e ha avuto risposta (domande_di())."""
    nome = 'taccuino_parole.txt'

    def __init__(self, cr, per_pergamena):
        super().__init__(cr)
        self.per_pergamena = per_pergamena
        self.dette = None          # il Cronista.dette dell'ultima lettura
        self.lette = {}            # id di conversazione -> le sue domande (domande_di()): una conversazione non cambia piu'

    def aggiorna(self):
        cr = self.cr
        pid = cr.diario.partita()
        if pid is None or not registro.con_conversazioni(cr.db):
            return
        # la tabella si rilegge quando il cronista ha scordato le parole dette (Cronista.dette: una conversazione nuova, i
        # rami, un'altra partita), non a ogni stato
        if cr.dette is None or cr.dette[0] != cr.partita:
            cr.dette = (cr.partita, time.monotonic(), {})
        if cr.dette is not self.dette:
            self.dette, self.chiave = cr.dette, None
        conosciuti = set((cr.mem if pid == cr.partita else cr.memoria_di(pid)).get('conosciuti') or [])
        chiave = (pid, len(cr.eseguite), len(conosciuti))
        if chiave == self.chiave and self.firma_file() == self.firma:
            return
        blocchi = []
        chi = registro.sql_interlocutore(cr.db)
        per_png = registro.parole_contate(cr.db, pid, vive=True)
        domande = {}
        for cid, npc in cr.db.execute('SELECT id, %s FROM conversazioni WHERE partita=? AND abbandonata=0' % chi, (pid,)).fetchall():
            if cid not in self.lette:
                self.lette[cid] = domande_di(registro.carica(
                    cr.db.execute('SELECT righe FROM conversazioni WHERE id=?', (cid,)).fetchone()[0], []))
            if npc not in ALTARI:
                domande.setdefault(npc, set()).update(self.lette[cid])
        for npc, in cr.db.execute('SELECT %s AS chi FROM conversazioni WHERE partita=? AND abbandonata=0 GROUP BY chi '
                                  'ORDER BY MAX(id) DESC' % chi, (pid,)).fetchall():
            if npc is None or npc in diario_extra.NON_PERSONE:
                continue
            righe = sorted(((prima or '', w, chiesta, vista) for w, (chiesta, vista, prima) in per_png.get(npc, {}).items()))
            segni = [('+' if chiesta else '-', w) for _p, w, chiesta, vista in righe
                     if vista or registro.per_cercare(w)[:4] in domande.get(npc, ())]
            segni = [x for x in segni if x[0] == '-'] + [x for x in segni if x[0] == '+']
            if not segni:
                continue
            nome = diario_extra.nome_persona(cr, npc) if npc in conosciuti else None
            nome = self.per_pergamena(nome) if nome else ''
            testa = 'PNG %d%s' % (npc, ' ' + nome if nome else '')
            blocchi.append('\n'.join([testa] + [s + self.per_pergamena(diario_extra.parola_bella(cr, w)) for s, w in segni]))
        self.pubblica('\n'.join(blocchi) + '\n' if blocchi else '')
        self.chiave = chiave
