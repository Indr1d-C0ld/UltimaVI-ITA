"""Il diario che ricorda (onda 2 dell'audit del 15/12/2026, sessione DIARIO; RAPPORTO.md, «Profondità» 4, 5 e 6).

Quello che il cronista aggiunge al diario in gioco (privato/diario_gioco.txt, tasto J) e che il Diario del sito legge
dalla memoria della partita (inc/api_diario.php):

- **Voci di taverna** (Voci): a ogni giorno di gioco nuovo una diceria, costruita da una parola evidenziata e mai
  chiesta (tabella parole_png delle conversazioni: la parola l'avete vista, quindi non anticipa nulla), da una missione
  cominciata e non finita (un «filo aperto»), con lo spoiler «Prudente» anche dall'indizio vago del suo prossimo passo
  e con «Tutto» da una missione non ancora cominciata; senza nulla da dire, una voce qualunque. Le voci sono tre, una
  per livello di spoiler, e restano nella memoria 'voci' della partita ([{giorno, voci: [v0, v1, v2]}], le ultime
  MAX_VOCI): la voce di un giorno non cambia piu', e il Diario del sito la mette nel capitolo di quel giorno.
- **Quasi fatti** (quasi_fatti()): i traguardi a soglia con l'avanzamento piu' alto (memoria 'avanzamento', della
  partita e della carriera), senza quelli che il livello di spoiler copre (come celata() di traguardi.js).
- **Missioni ferme** (ultimi_passi(), note_missione()): per ogni missione aperta i giorni di gioco dall'ultimo passo
  e, quando il livello lo consente, la persona del passo dopo (dove.png di dati/indizi.json) con le parole che le avete
  sentito dire e non le avete mai chiesto: «A Mariah non avete mai chiesto di "tavola".»

Niente di qui scrive righe nella cronaca: la sola scrittura e' la memoria 'voci', una volta per giorno di gioco
(Cronista.giro_dello_stato(), prima di salva_memoria()). Un errore non ferma mai la cronaca: si dice una volta."""
import re
import sys
import zlib

from telemetria import minuti_di_gioco, minuti_del_gioco

VOCI = 'voci'               # la chiave della memoria della partita
MAX_VOCI = 120              # i giorni di gioco di cui si tengono le voci (le piu' recenti)
QUASI = 5                   # i traguardi di «Quasi fatti» al piu'
QUASI_DIARIO = 3            # quelli del diario in gioco (la pergamena e' piccola)
FERMA = 2                   # giorni di gioco senza passi dopo i quali una missione e' «ferma»
MAX_PAROLE = 3              # parole mai chieste per persona, nel diario in gioco
RECENTI = 7                 # le voci dei giorni precedenti che non si ripetono (stessa parola, stessa missione)
NON_PERSONE = frozenset({1})   # l'Avatar non e' una persona a cui chiedere

# I modelli delle voci: testo nostro, nel tono della taverna, al «voi» come il resto del sito. Le parole fra « » sono
# quelle del gioco (la parola evidenziata, il titolo della missione, l'indizio del sito).
MODELLI_PAROLA = (
    'Al bancone si mormora che {nome} vi abbia parlato di «{parola}», e che non gliene abbiate chiesto nulla.',
    'Fra un boccale e l\'altro, qualcuno ricorda che {nome} aveva nominato «{parola}». Chissà che cosa intendeva.',
    'Un avventore giura che su «{parola}» {nome} sappia più di quanto ha detto. Nessuno gliel\'ha ancora chiesto.',
    'La locandiera si sporge sul banco: {nome} ha nominato «{parola}», e voi nemmeno una domanda?',
)
MODELLI_FILO = (
    'Alla taverna c\'è chi chiede ancora come sia finita la faccenda di «{titolo}».',
    'Si brinda, si canta, e prima o poi qualcuno tira fuori «{titolo}»: tutti vogliono sapere come andrà a finire.',
)
MODELLI_FERMA = (
    'Sono {giorni} giorni che non si sente niente di nuovo su «{titolo}», e alla taverna si cominciano a fare scommesse.',
    'Da {giorni} giorni nessuno porta notizie di «{titolo}»: il taverniere dice che le faccende lasciate a metà '
    'inacidiscono come il vino.',
)
MODELLI_INDIZIO = (
    'A proposito di «{titolo}», un vecchio al bancone borbotta: «{indizio}»',
    'Un menestrello di passaggio, sentito parlare di «{titolo}», abbassa la voce: «{indizio}»',
)
MODELLI_NUOVA = (
    'Si racconta di una faccenda che nessuno ha ancora sbrogliato, dalle parti di {luogo}: «{titolo}».',
    'Un mercante appena arrivato parla di {luogo} e di una storia rimasta in sospeso: «{titolo}».',
)
GENERICHE = (
    'Stasera al bancone non si parla d\'altro che dei gargoyle e delle loro incursioni.',
    'Si brinda alla salute dell\'Avatar, tornato in Britannia quando più serviva.',
    'Un mercante di passaggio si lamenta delle strade: troppi briganti, troppo pochi cavalieri.',
    'Nessuna voce nuova, stasera: solo boccali e vecchie canzoni.',
    'Due pescatori litigano sul prezzo del pesce; della guerra coi gargoyle, stasera, non vuole parlare nessuno.',
    'Il bardo della taverna accorda il liuto e chiede a tutti una storia nuova. Nessuno ne ha una.',
)
TIPI_VOCE = ('parola', 'filo', 'indizio', 'nuova')


def giorno_di(data):
    """Il giorno di gioco ('M-GG-AAAA') come numero di giorni dall'anno 0; None se la data non si legge."""
    if not isinstance(data, str) or not re.match(r'^\d{1,2}-\d{1,2}-\d{1,4}$', data):
        return None
    m = minuti_di_gioco({'data': data, 'ora': '00:00'})
    return m // (24 * 60) if m else None


def scegli(lista, seme):
    return lista[seme % len(lista)] if lista else None


def seme_di(*parti):
    return zlib.crc32('/'.join(str(p) for p in parti).encode('utf-8'))


def nome_persona(cr, n):
    """Il nome di una persona da personaggi.json (None se non ce l'ha: santuari, statue, attori senza nome)."""
    p = cr.png.get(n) if isinstance(n, int) else None
    nome = p.get('nome') if isinstance(p, dict) else None
    return nome.strip() if isinstance(nome, str) and nome.strip() else None


def nomi_propri(cr):
    """{minuscolo: Maiuscolo} dei nomi di persone e luoghi: una parola chiave come «geoffrey» si scrive «Geoffrey»."""
    v = getattr(cr, '_nomi_propri', None)
    if v is None:
        v = {}
        for p in cr.png.values():
            if isinstance(p.get('nome'), str):
                for w in p['nome'].split():
                    v.setdefault(w.lower(), w)
        for l in cr.luoghi:
            for k in ('nome', 'en'):
                if isinstance(l.get(k), str) and ' ' not in l[k]:
                    v.setdefault(l[k].lower(), l[k])
        cr._nomi_propri = v
    return v


def parola_bella(cr, parola):
    return nomi_propri(cr).get(parola, parola)


def parole_mai_chieste(cr, pid, npc=None):
    """[(npc, parola)] delle parole evidenziate viste e mai chieste nella partita (parole_png), nell'ordine in cui sono
    comparse; con npc, di una persona sola. Senza la tabella (una cronaca di prima), nessuna."""
    try:
        q = 'SELECT npc, parola FROM parole_png WHERE partita=? AND vista>0 AND chiesta=0'
        a = [pid]
        if npc is not None:
            q, a = q + ' AND npc=?', a + [npc]
        return [(n, w) for n, w in cr.db.execute(q + ' ORDER BY prima_reale, npc, parola', a)
                if isinstance(n, int) and isinstance(w, str) and w and n not in NON_PERSONE]
    except Exception:
        return []


def firma_parole(cr, pid):
    """Quante parole ha la partita e quante chieste: cambia quando arriva una conversazione."""
    try:
        return tuple(cr.db.execute('SELECT COUNT(*), TOTAL(chiesta) FROM parole_png WHERE partita=?', (pid,)).fetchone())
    except Exception:
        return None


def ha_parlato(cr, pid, npc):
    """Vero se nella partita c'e' una conversazione con questa persona (anche solo una parola registrata)."""
    try:
        if cr.db.execute('SELECT 1 FROM parole_png WHERE partita=? AND npc=? LIMIT 1', (pid, npc)).fetchone():
            return True
        return cr.db.execute('SELECT 1 FROM conversazioni WHERE partita=? AND COALESCE(script, npc)=? LIMIT 1',
                             (pid, npc)).fetchone() is not None
    except Exception:
        return False


# ----- quasi fatti -----------------------------------------------------------------------------------------------------
def spoiler_di(t):
    v = t.get('spoiler')
    return min(int(v), 2) if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0 else 0


def visibile(t, livello):
    """Come la griglia di traguardi.js per un traguardo non ancora sbloccato (regola comune con «Quasi fatti» della
    pagina Traguardi): i segreti solo con «Tutto» (con «Prudente» la griglia li tiene coperti); con «Nessuno» niente
    traguardi che anticipano, con «Prudente» non quelli che anticipano di piu' (spoiler 2)."""
    if livello < 2 and t.get('segreto'):
        return False
    return spoiler_di(t) <= livello


def avanzamento_di(cr, pid):
    """{id: [n, soglia]} della partita (dalla memoria in uso, se e' quella corrente) e della carriera."""
    mem = cr.mem.get('avanzamento') if pid == cr.partita and getattr(cr, 'mem', None) else cr.memoria_di(pid, 'avanzamento')
    av = dict(mem) if isinstance(mem, dict) else {}
    car = getattr(cr, 'avanz_carriera', None)
    if isinstance(car, dict):
        for k, v in car.items():
            av.setdefault(k, v)
    return av


def quasi_fatti(cr, pid, livello, quanti=QUASI):
    """[(traguardo, n, soglia)] dei traguardi a soglia piu' vicini, visibili al livello: n/soglia decrescente, a pari
    merito la soglia piu' piccola, poi il titolo (la stessa regola di «Quasi fatti» nella pagina Traguardi)."""
    per_id = {t['id']: t for t in list(cr.traguardi) + list(getattr(cr, 'traguardi_carriera', []))
              if isinstance(t, dict) and isinstance(t.get('id'), str)}
    voci = []
    for k, v in avanzamento_di(cr, pid).items():
        t = per_id.get(k)
        if not t or not isinstance(v, list) or len(v) != 2 or not isinstance(t.get('titolo'), str):
            continue
        n, soglia = v
        if not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (n, soglia)):
            continue
        if soglia <= 1 or n <= 0 or n >= soglia or not visibile(t, livello):
            continue
        voci.append((-n / soglia, soglia, t['titolo'], t, n, soglia))
    voci.sort(key=lambda x: x[:3])
    return [(t, n, soglia) for _, _, _, t, n, soglia in voci[:quanti]]


def misura(n, soglia):
    """«3 su 6» per le soglie piccole, «45%» per le grandi (passi, oro, uccisioni)."""
    if soglia <= 20:
        return '%d su %d' % (n, soglia)
    return '%d%%' % (100 * n // soglia)


def chiave_quasi(voci):
    """Cio' che il diario in gioco mostra dei «Quasi fatti»: le percentuali a passi di 5, perche' i traguardi dei passi
    camminati non lo facciano ricomporre a ogni passo."""
    return tuple((t['id'], n if soglia <= 20 else 5 * (100 * n // soglia // 5)) for t, n, soglia in voci)


# ----- missioni ferme --------------------------------------------------------------------------------------------------
def ultimi_passi(cr, pid):
    """{missione: 'M-GG-AAAA HH:MM'} dell'ultimo passo di ogni missione, dalle righe 'quest' del diario (rif
    'missione/passo'): l'ultima scritta, che e' l'ultimo passo vissuto anche dopo un caricamento. Onda 3: non quelle
    annullate da un caricamento (il futuro abbandonato), se la cronaca ha gia' la colonna."""
    ultimi = {}
    filtro = ' AND annullata=0' if 'annullata' in {r[1] for r in cr.db.execute('PRAGMA table_info(eventi)')} else ''
    for rif, gioco in cr.db.execute("SELECT rif, gioco FROM eventi WHERE partita=? AND tipo='quest' AND rif IS NOT NULL%s "
                                    'ORDER BY id' % filtro, (pid,)):
        if isinstance(rif, str) and '/' in rif and isinstance(gioco, str):
            ultimi[rif.split('/', 1)[0]] = gioco
    return ultimi


def giorni_fra(gioco, data):
    """Giorni di gioco interi dal momento 'gioco' ('M-GG-AAAA HH:MM') alla data 'M-GG-AAAA' (mai negativi)."""
    a, b = minuti_del_gioco(gioco), giorno_di(data)
    if not a or b is None:
        return None
    return max(0, b - a // (24 * 60))


def persona_del_passo(cr, indizi, chiave):
    x = indizi.get(chiave) if isinstance(indizi, dict) else None
    dove = x.get('dove') if isinstance(x, dict) else None
    n = dove.get('png') if isinstance(dove, dict) else None
    return n if isinstance(n, int) and not isinstance(n, bool) and nome_persona(cr, n) else None


def indizio_vago(indizi, chiave):
    x = indizi.get(chiave) if isinstance(indizi, dict) else None
    t = x.get('indizi') if isinstance(x, dict) else None
    return t[0].strip() if isinstance(t, list) and t and isinstance(t[0], str) and t[0].strip() else ''


def persona_concessa(cr, indizi, chiave, livello):
    """La persona del prossimo passo, se il livello la lascia dire: con «Tutto» sempre; con «Prudente» solo se
    l'indizio vago, che il diario mostra gia', la nomina; con «Nessuno» mai."""
    n = persona_del_passo(cr, indizi, chiave)
    if n is None or livello == 0:
        return None
    if livello == 2:
        return n
    nome = nome_persona(cr, n)
    return n if re.search(r'\b%s\b' % re.escape(nome), indizio_vago(indizi, chiave)) else None


def note_missione(cr, pid, livello, indizi, q, passo, fatti, ultimi, oggi):
    """Le righe in piu' di una missione aperta nel diario in gioco: «Ferma da N giorni.» e, quando il livello lo
    consente, le parole mai chieste alla persona del prossimo passo."""
    note = []
    if fatti and oggi and q.get('id') in ultimi:
        g = giorni_fra(ultimi[q['id']], oggi)
        if g is not None and g >= FERMA:
            note.append('Ferma da %d giorni.' % g)
    chiave = '%s/%s' % (q.get('id'), passo.get('id'))
    n = persona_concessa(cr, indizi, chiave, livello)
    if n is not None:
        nome = nome_persona(cr, n)
        parole = [w for _, w in parole_mai_chieste(cr, pid, n)][:MAX_PAROLE]
        if parole:
            note.append('A %s non avete mai chiesto di %s.' % (nome, ', '.join('«%s»' % parola_bella(cr, w) for w in parole)))
        elif livello == 2 and not ha_parlato(cr, pid, n):
            note.append('Con %s non avete ancora parlato.' % nome)
    return note


# ----- voci di taverna -------------------------------------------------------------------------------------------------
def voci_di(cr, pid):
    v = cr.mem.get(VOCI) if pid == cr.partita and getattr(cr, 'mem', None) else cr.memoria_di(pid, VOCI)
    return [x for x in v if isinstance(x, dict) and isinstance(x.get('giorno'), str)] if isinstance(v, list) else []


def fondi_voci(va, vb):
    """Le voci di due partite che si uniscono (Cronista.unisci(), fondi_memorie()): un giorno una volta sola, vale
    quella della seconda (la partita in cui l'altra confluisce), nell'ordine dei giorni di gioco."""
    per = {}
    for v in (va if isinstance(va, list) else []) + (vb if isinstance(vb, list) else []):
        if isinstance(v, dict) and giorno_di(v.get('giorno')) is not None:
            per[v['giorno']] = v
    return sorted(per.values(), key=lambda v: giorno_di(v['giorno']))[-MAX_VOCI:]


def voce_del_giorno(cr, pid, data, livello):
    """Il testo della voce del giorno 'data' (o, senza, dell'ultimo giorno che ne ha una) al livello; None se nessuna."""
    voci = voci_di(cr, pid)
    scelta = next((x for x in reversed(voci) if x['giorno'] == data), None) or (voci[-1] if voci else None)
    lista = scelta.get('voci') if scelta else None
    v = lista[livello] if isinstance(lista, list) and len(lista) == 3 else None
    return v.get('testo') if isinstance(v, dict) and isinstance(v.get('testo'), str) else None


class Voci:
    """La voce di taverna di ogni giorno di gioco (memoria 'voci' della partita corrente)."""

    def __init__(self, cr):
        self.cr = cr
        self.detto = False

    def giorno(self, s):
        """Dallo stato della partita corrente, dopo valuta_catalogo(): se il giorno di gioco non ha ancora la sua voce,
        la si compone (in self.cr.mem: la scrive salva_memoria()). Un errore si dice una volta e non ferma il giro."""
        try:
            self._giorno(s)
        except Exception as e:
            if not self.detto:
                self.detto = True
                print('cronista: voci di taverna non composte per ora (%s: %s)' % (type(e).__name__, e), file=sys.stderr)

    def _giorno(self, s):
        cr = self.cr
        data = s.get('data') if isinstance(s, dict) else None
        g = giorno_di(data)
        if g is None or cr.partita is None or not isinstance(getattr(cr, 'mem', None), dict):
            return
        voci = voci_di(cr, cr.partita)
        if any(x['giorno'] == data for x in voci):
            return
        nuova = {'giorno': data, 'voci': [self.componi(cr.partita, data, g, voci, livello) for livello in (0, 1, 2)]}
        cr.mem[VOCI] = (voci + [nuova])[-MAX_VOCI:]

    def candidati(self, pid, data, recenti):
        """{tipo: [candidato]} per i quattro tipi di voce; ogni candidato e' un dizionario con i campi dei modelli."""
        cr = self.cr
        parole = []
        for n, w in parole_mai_chieste(cr, pid):
            nome = nome_persona(cr, n)
            if nome:
                parole.append({'npc': n, 'parola': w, 'nome': nome, 'p': parola_bella(cr, w)})
        diario = cr.diario
        diario.leggi_indizi()
        fatti = frozenset('%s/%s' % f for f in cr.fatti)
        esclusi = frozenset('%s/%s' % f for f in getattr(cr, 'esclusi', ()))
        # onda 3: una missione con soli passi esclusi non e' un filo aperto (codice-onda2.md, rilievo 1)
        aperte, _ = diario.missioni(pid, fatti, esclusi)
        fatti = fatti - esclusi
        ultimi = ultimi_passi(cr, pid)
        fili, indizi = [], []
        for q, passo, n, tutti in aperte:
            if not n or not isinstance(q.get('titolo'), str):
                continue
            giorni = giorni_fra(ultimi.get(q.get('id'), ''), data) if q.get('id') in ultimi else None
            fili.append({'quest': q.get('id'), 'titolo': q['titolo'], 'giorni': giorni})
            vago = diario.indizio('%s/%s' % (q.get('id'), passo.get('id')))
            if vago:
                indizi.append({'quest': q.get('id'), 'titolo': q['titolo'], 'indizio': vago})
        aperti = {q.get('id') for q, _, _, _ in aperte}
        nuove = []
        for q in cr.catalogo.get('quest', []):
            if not isinstance(q, dict) or q.get('id') in aperti:
                continue
            passi = q.get('passi') if isinstance(q.get('passi'), list) else []
            if passi and not any(('%s/%s' % (q.get('id'), p.get('id'))) in fatti for p in passi if isinstance(p, dict)) \
                    and isinstance(q.get('titolo'), str) and isinstance(q.get('luogo'), str):
                nuove.append({'quest': q.get('id'), 'titolo': q['titolo'], 'luogo': q['luogo']})
        # le parole e le missioni delle voci dei giorni appena passati si ripetono il piu' tardi possibile: restano i
        # candidati usati meno di recente (mai usati, prima di tutti)
        usate = {}
        for i, x in enumerate(recenti):
            if x.get('parola'):
                usate[('parola', x.get('npc'), x.get('parola'))] = i
            if x.get('quest'):
                usate[('quest', x.get('quest'))] = i

        def fresche(lista):
            def uso(c):
                k = ('parola', c.get('npc'), c.get('parola')) if c.get('parola') else ('quest', c.get('quest'))
                return usate.get(k, -1)
            if not lista:
                return lista
            meno = min(uso(c) for c in lista)
            return [c for c in lista if uso(c) == meno]
        return {'parola': fresche(parole), 'filo': fresche(fili), 'indizio': fresche(indizi), 'nuova': fresche(nuove)}

    def componi(self, pid, data, g, precedenti, livello):
        """La voce di un giorno a un livello: {tipo, testo} e, per una parola, npc e parola; per una missione, quest."""
        recenti = []
        for x in precedenti[-RECENTI:]:
            v = x.get('voci')
            if isinstance(v, list) and len(v) == 3 and isinstance(v[livello], dict):
                recenti.append(v[livello])
        if not hasattr(self, '_cache') or self._cache[0] != (pid, data, len(precedenti)):
            self._cache = ((pid, data, len(precedenti)), {})
        cand = self._cache[1].get(livello)
        if cand is None:
            cand = self._cache[1][livello] = self.candidati(pid, data, recenti)
        ammessi = {0: ('parola', 'filo'), 1: ('parola', 'filo', 'indizio'), 2: TIPI_VOCE}[livello]
        tipi = [t for t in ammessi if cand[t]]
        if not tipi:
            return {'tipo': 'generica', 'testo': scegli(GENERICHE, seme_di(pid, data, 'generica'))}
        tipo = tipi[g % len(tipi)]
        c = scegli(cand[tipo], seme_di(pid, data, tipo))
        s = seme_di(pid, data, tipo, 'modello')
        if tipo == 'parola':
            return {'tipo': tipo, 'npc': c['npc'], 'parola': c['parola'],
                    'testo': scegli(MODELLI_PAROLA, s).format(nome=c['nome'], parola=c['p'])}
        if tipo == 'filo':
            if c['giorni'] is not None and c['giorni'] >= FERMA:
                testo = scegli(MODELLI_FERMA, s).format(titolo=c['titolo'], giorni=c['giorni'])
            else:
                testo = scegli(MODELLI_FILO, s).format(titolo=c['titolo'])
            return {'tipo': tipo, 'quest': c['quest'], 'testo': testo}
        if tipo == 'indizio':
            indizio = c['indizio'] if c['indizio'][-1:] in '.!?…' else c['indizio'] + '.'
            return {'tipo': tipo, 'quest': c['quest'], 'testo': scegli(MODELLI_INDIZIO, s).format(titolo=c['titolo'],
                                                                                                   indizio=indizio)}
        return {'tipo': tipo, 'quest': c['quest'], 'testo': scegli(MODELLI_NUOVA, s).format(titolo=c['titolo'],
                                                                                             luogo=c['luogo'])}


# ----- il diario in gioco ----------------------------------------------------------------------------------------------
def oggi_di(cr, pid):
    """La data di gioco di adesso per la partita: quella dell'ultimo stato se e' la corrente, se no dell'ultima riga."""
    if pid == cr.partita and isinstance(cr.prec, dict) and giorno_di(cr.prec.get('data')) is not None:
        return cr.prec['data']
    r = cr.db.execute('SELECT gioco FROM eventi WHERE partita=? AND gioco IS NOT NULL ORDER BY id DESC LIMIT 1',
                      (pid,)).fetchone()
    data = r[0].split(' ')[0] if r and isinstance(r[0], str) else None
    return data if giorno_di(data) is not None else None


def firma(cr, pid, livello):
    """Cio' da cui dipendono le parti nuove del diario in gioco (la chiave di DiarioGioco.aggiorna())."""
    oggi = oggi_di(cr, pid)
    return (oggi, voce_del_giorno(cr, pid, oggi, livello), chiave_quasi(quasi_fatti(cr, pid, livello, QUASI_DIARIO)),
            firma_parole(cr, pid))


def in_cima(cr, pid, livello):
    """Le sezioni del diario in gioco prima della CRONACA: [(titolo, [paragrafi])]. La voce di taverna di oggi e i
    traguardi quasi fatti."""
    sezioni = []
    oggi = oggi_di(cr, pid)
    voce = voce_del_giorno(cr, pid, oggi, livello)
    if voce:
        sezioni.append(('VOCE DI TAVERNA', [voce]))
    quasi = quasi_fatti(cr, pid, livello, QUASI_DIARIO)
    if quasi:
        sezioni.append(('QUASI FATTI', ['%s: %s.' % (t['titolo'].rstrip('.!?'), misura(n, soglia)) for t, n, soglia in quasi]))
    return sezioni


class NoteMissioni:
    """Le note delle missioni aperte del diario in gioco, con le letture fatte una volta per composizione."""

    def __init__(self, cr, pid, livello, indizi):
        self.cr, self.pid, self.livello, self.indizi = cr, pid, livello, indizi if isinstance(indizi, dict) else {}
        self.ultimi = ultimi_passi(cr, pid)
        self.oggi = oggi_di(cr, pid)

    def ferma(self, q, fatti):
        """«Ferma da N giorni.», subito sotto il conto dei passi (o niente)."""
        return [t for t in self.tutte(q, {}, fatti) if t.startswith('Ferma da ')]

    def persone(self, q, passo):
        """Le parole mai chieste alla persona del prossimo passo, dopo l'indizio (o niente)."""
        return [t for t in self.tutte(q, passo, 0) if not t.startswith('Ferma da ')]

    def tutte(self, q, passo, fatti):
        return note_missione(self.cr, self.pid, self.livello, self.indizi, q, passo, fatti, self.ultimi, self.oggi)
