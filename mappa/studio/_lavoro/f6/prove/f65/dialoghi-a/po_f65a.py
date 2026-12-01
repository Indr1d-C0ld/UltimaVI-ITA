#!/usr/bin/env python3
"""F6.5, consegne, Charlotte e Mortude (dialoghi-a): le voci di traduzione/dialoghi.po dei listati di questo lavoro.

Lo stesso metodo di f6/prove/f64/dialoghi-a/po_f64a.py: rifa' per il solo dialoghi.po cio' che fa `u6it.py extract`
(le voci in ordine di listato, dai listati di mod/converse dove ci sono; le traduzioni gia' presenti restano), poi
scrive la traduzione al "voi" delle voci nuove (T, sotto) e cambia le sole traduzioni elencate in RITRADUCI (il
facoltativo: le domande di Anya e Nomaan col nome del giocatore).

Due agenti toccano dialoghi.po insieme: le voci dei listati NON di questo lavoro si ricopiano tali e quali dal catalogo
di oggi, nell'ordine in cui ci sono, anche se i listati dell'altro agente hanno gia' testi nuovi non ancora nel catalogo
(li aggiunge il suo script). Questo script tocca solo le voci di MIEI. Si lancia sotto il lucchetto comune:

  flock /data/claude/ultima6/traduzione/.dialoghi.lock python3 po_f65a.py --progetto

  python3 po_f65a.py USCITA.po          scrive il catalogo in USCITA.po (non tocca traduzione/)
  python3 po_f65a.py --progetto         scrive traduzione/dialoghi.po, solo se il confronto e' pulito: aggiunge le
                                        voci di questo lavoro, cambia le traduzioni di RITRADUCI e nient'altro
  python3 po_f65a.py --verifica         non scrive: rilegge il catalogo, controlla che le voci di T e RITRADUCI ci
                                        siano con la loro traduzione e che riscritto torni identico byte per byte
  --radice DIR                          un'altra radice del progetto (una copia di prova in scratch, con tools/,
                                        mod/ e traduzione/ suoi): legge i listati e il catalogo di DIR

Non chiama `u6it.py extract`, che riscriverebbe anche src/ e gli altri cataloghi.
"""
import os
import sys
import tempfile

ROOT = '/data/claude/ultima6'
if '--radice' in sys.argv:
    i = sys.argv.index('--radice')
    ROOT = os.path.abspath(sys.argv[i + 1])
    del sys.argv[i:i + 2]
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import u6conv  # noqa: E402
import u6it  # noqa: E402
import u6lib  # noqa: E402
import u6po  # noqa: E402

assert os.path.dirname(os.path.dirname(os.path.abspath(u6it.__file__))) == ROOT, u6it.__file__
PO = os.path.join(ROOT, 'traduzione', 'dialoghi.po')
PRIMA = '/data/claude/ultima6/mappa/studio/_lavoro/f6/prima_f65/traduzione/dialoghi.po'  # il catalogo prima della F6.5
MIEI = ('A075_Sandy', 'A035_Ephemerides', 'A061_Pridgarm', 'B017_Homer', 'B057_Morchella', 'A095_Charlotte',
        'B002_Mortude', 'A015_Anya', 'A044_Nomaan')

# Le traduzioni delle voci nuove: (msgctxt, msgid) -> msgstr. Al "voi" (traduzione/glossario.md).
T = {
    # Ephemerides (A035): la consegna fallita dice la sua frase dell'originale per chi non ha la lente, dopo una pausa
    # (WAIT): la stessa voce di "risposta a: vort,lens,conc", con "\n\n" davanti, perche' due TEXT di seguito il
    # builder li rifiuta (si rileggerebbero come uno solo). La traduzione e' quella di oggi, con "\n\n" davanti.
    ('A035_Ephemerides', '\n\n"When you bring me a glass @sword, I should be able to duplicate your lens for you."\n'):
        '\n\n"Quando mi porterete una @spada di vetro, dovrei riuscire a duplicarvi la lente."\n',
}

# Il facoltativo (4): le domande con un numero che finivano col nome del giocatore ($Y). La risposta si scrive sulla
# riga della domanda, larga 17 colonne, e con un nome lungo la somma andava a capo a meta' (tools/README.md, «Domande
# con un numero»; f6/prove/f64/fix-dialoghi/verifica_prompt.txt, righe «segue»). Col nome prima della domanda, per ogni
# colonna d'inizio e ogni nome restano almeno 5 colonne libere (verifica_nomi.py qui accanto).
# (msgctxt, msgid) -> (traduzione di oggi, traduzione nuova)
RITRADUCI = {
    ('A015_Anya', '"My price is 4 gold for each ration. How many do you want, $Y?" '):
        ('"Chiedo 4 monete d\'oro per razione. Quante ne volete, $Y?" ',
         '"Chiedo 4 monete d\'oro per razione, $Y. Quante ne volete?" '),
    ('A044_Nomaan', '"How many dozens do you want, $Y?" '):
        ('"Quante dozzine ne volete, $Y?" ',
         '"$Y, quante dozzine ne volete?" '),
}


def base(ctxt):
    return ctxt.split('|')[0]


def estrai():
    """Le voci dei dialoghi come le scrive `u6it.py extract` (cmd_extract, solo dialoghi.po)."""
    conv = []
    for letter, k, raw in u6it.converse_items():
        if raw is None:
            continue
        s, _ = u6lib.unpack_converse(raw)
        sc = u6conv.parse(s)
        sid = u6it.script_id(letter, k, sc)
        modpath = os.path.join(u6it.MOD, 'converse', sid + '.u6s')
        if os.path.exists(modpath):
            sc = u6conv.from_listing(open(modpath, encoding='latin-1').read())
        for ctxt, text, com in u6it.converse_units(sid, sc):
            conv.append(u6po.Entry(ctxt, u6it.dec(text), comments=[com] if com else []))
    return u6it.dedup(conv)


def riscrive_uguale(path):
    """Il catalogo riletto e riscritto torna identico byte per byte?"""
    entries = list(u6po.read(path).values())
    fd, tmp = tempfile.mkstemp(suffix='.po')
    os.close(fd)
    try:
        u6po.write(tmp, entries, 'CONVERSE.A CONVERSE.B')
        return open(tmp, 'rb').read() == open(path, 'rb').read()
    finally:
        os.remove(tmp)


def verifica(path):
    po = u6po.read(path)
    errori = 0
    for k, v in T.items():
        e = po.get(k)
        if e is None or e.msgstr != v:
            print('  MANCA o diversa:', k[0], repr(k[1][:70]), repr(e.msgstr[:70]) if e else None)
            errori += 1
    for k, (_, nuova) in RITRADUCI.items():
        e = po.get(k)
        if e is None or e.msgstr != nuova:
            print('  NON RITRADOTTA:', k[0], repr(k[1][:70]), repr(e.msgstr[:70]) if e else None)
            errori += 1
    uguale = riscrive_uguale(path)
    print('voci di questo lavoro: %d di %d presenti; riscritto %s' % (
        len(T) + len(RITRADUCI) - errori, len(T) + len(RITRADUCI),
        'identico byte per byte' if uguale else 'DIVERSO'))
    return errori == 0 and uguale


def main():
    if '--verifica' in sys.argv:
        sys.exit(0 if verifica(PO) else 1)
    progetto = '--progetto' in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    out = PO if progetto else (args[0] if args else None)
    if not out:
        sys.exit(__doc__)
    old = u6po.read(PO)
    prima = u6po.read(PRIMA)
    estratte = estrai()
    vecchie = {}
    for k, e in old.items():
        vecchie.setdefault(base(k[0]), []).append(e)
    ordine, per_sid = [], {}
    for e in estratte:
        s = base(e.ctxt)
        if s not in per_sid:
            per_sid[s] = []
            ordine.append(s)
        per_sid[s].append(e)
    entries = []
    nuove, mancano, ritradotte, ritoccate, altrui, cambiate, conflitti, commenti = [], [], [], [], [], [], [], []
    for s in ordine:
        if s not in MIEI:
            ve = vecchie.get(s)
            if ve is None:                    # mai successo: un listato senza voci nel catalogo
                entries += per_sid[s]
                continue
            chiavi_v = {(e.ctxt, e.msgid) for e in ve}
            altrui += [e for e in per_sid[s] if (e.ctxt, e.msgid) not in chiavi_v]
            entries += ve                     # le voci degli altri restano come sono
            continue
        for e in per_sid[s]:
            o = old.get((e.ctxt, e.msgid))
            k = (e.ctxt, e.msgid)
            if o:                               # come po_merge: la traduzione presente resta
                e.msgstr, e.flags = o.msgstr, o.flags
                e.comments += [c for c in o.comments if c not in e.comments and c.startswith(u6it.MANUAL_NOTES)]
                if e.comments != o.comments:
                    commenti.append((e, o.comments))
                if k in RITRADUCI:
                    vecchia, nuova = RITRADUCI[k]
                    if o.msgstr == vecchia:
                        e.msgstr = nuova
                        cambiate.append(e)
                    elif o.msgstr != nuova:
                        conflitti.append(e)
                elif k in T and o.msgstr != T[k]:
                    if k in prima:
                        ritradotte.append(e)        # una voce di prima della F6.5: non la tocco
                    else:
                        e.msgstr = T[k]             # una voce di questo lavoro ritoccata: vale T
                        ritoccate.append(e)
                entries.append(e)
                continue
            nuove.append(e)
            if k in T:
                e.msgstr = T[k]
            else:
                mancano.append(e)
            entries.append(e)
    visti = set(ordine)
    orfane = [e for s, ve in vecchie.items() if s not in visti for e in ve]
    entries += orfane
    chiavi = {(e.ctxt, e.msgid) for e in entries}
    tolte = [k for k in old if k not in chiavi and k in prima]            # voci di prima della F6.5 sparite
    sostituite = [k for k in old if k not in chiavi and k not in prima]   # voci di questo lavoro riscritte
    inutili = [k for k in list(T) + list(RITRADUCI) if k not in chiavi]
    print('radice %s' % ROOT)
    print('voci nel catalogo: %d (prima %d)' % (len(entries), len(old)))
    print('voci nuove di questo lavoro: %d' % len(nuove))
    for e in nuove:
        print('  +', e.ctxt, repr(e.msgid[:70]), '->', repr(e.msgstr[:70]))
    print('traduzioni cambiate (RITRADUCI): %d' % len(cambiate))
    for e in cambiate:
        print('  ~', e.ctxt, repr(e.msgid[:70]), '->', repr(e.msgstr[:70]))
    for e, vc in commenti:
        print('  commento cambiato', e.ctxt, repr(e.msgid[:50]), vc, '->', e.comments)
    for e in ritoccate:
        print('  RITOCCATA (voce di questo lavoro)', e.ctxt, repr(e.msgid[:70]))
    for k in sostituite:
        print('  SOSTITUITA (voce non piu\' in nessun listato, non di prima della F6.5)', k[0], repr(k[1][:70]))
    if altrui:
        print('voci nuove nei listati di ALTRI lavori, lasciate ai loro script: %d (%s)'
              % (len(altrui), ', '.join(sorted({base(e.ctxt) for e in altrui}))))
    for e in orfane:
        print('  ORFANA (listato non estratto, voce lasciata)', e.ctxt, repr(e.msgid[:70]))
    for e in mancano:
        print('  SENZA TRADUZIONE', e.ctxt, repr(e.msgid[:70]))
    for k in tolte:
        print('  TOLTA (voce di prima della F6.5 non piu\' in nessun listato)', k[0], repr(k[1][:70]))
    for k in inutili:
        print('  TRADUZIONE SENZA VOCE', k[0], repr(k[1][:70]))
    for e in ritradotte:
        print('  GIA\' PRESENTE CON UN\'ALTRA TRADUZIONE', e.ctxt, repr(e.msgid[:70]))
    for e in conflitti:
        print('  RITRADUCI: LA TRADUZIONE DI OGGI NON E\' QUELLA ATTESA', e.ctxt, repr(e.msgid[:70]), repr(e.msgstr[:70]))
    if progetto and (tolte or inutili or ritradotte or orfane or conflitti
                     or [e for e in mancano if e.msgid.strip()]):
        sys.exit('non scrivo traduzione/dialoghi.po: il confronto non e\' pulito')
    u6po.write(out, entries, 'CONVERSE.A CONVERSE.B')
    print('scritto', out)
    if progetto:
        ok = verifica(out)
        print('verifica:', 'OK' if ok else 'NO')


if __name__ == '__main__':
    main()
