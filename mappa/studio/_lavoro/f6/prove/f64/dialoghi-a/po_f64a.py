#!/usr/bin/env python3
"""F6.4, dialoghi prima meta' (la colomba di Cove, "Troppo tardi?", l'obolo): le voci nuove di
traduzione/dialoghi.po.

Lo stesso metodo di f6/prove/f63/dialoghi/po_f63.py (e po_f62.py, po_f61.py): rifa' per il solo dialoghi.po cio'
che fa `u6it.py extract` (le voci in ordine di listato, dai listati di mod/converse dove ci sono; le traduzioni gia'
presenti restano), poi scrive la traduzione al "voi" delle voci nuove di questo lavoro (T, sotto).

In piu', perche' nella F6.4 due agenti toccano dialoghi.po insieme: le voci dei listati NON di questo lavoro
(MIEI) si ricopiano tali e quali dal catalogo di oggi, nell'ordine in cui ci sono, anche se i listati dell'altro
agente hanno gia' testi nuovi non ancora nel catalogo (li aggiunge il suo script). Questo script tocca solo le voci
di A019_Lazeena, B024_Artegal, B027_Sasha, B073_Goodscrafter, B074_Healer, B075_Weaponsmith, B076_Foodmaker,
A047_Heftimus. Va lanciato sotto il lucchetto comune:

  flock /data/claude/ultima6/traduzione/.dialoghi.lock python3 po_f64a.py --progetto

  python3 po_f64a.py USCITA.po          scrive il catalogo in USCITA.po (non tocca traduzione/)
  python3 po_f64a.py --progetto         scrive traduzione/dialoghi.po, solo se il confronto e' pulito: aggiunge
                                        le voci di questo lavoro e non cambia nient'altro
  --radice DIR                          un'altra radice del progetto (una copia di prova in scratch, con tools/,
                                        mod/ e traduzione/ suoi): legge i listati e il catalogo di DIR

Non chiama `u6it.py extract`, che riscriverebbe anche src/ e gli altri cataloghi.
"""
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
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
PRIMA = '/data/claude/ultima6/mappa/studio/_lavoro/f6/prima_f64/traduzione/dialoghi.po'  # il catalogo prima della F6.4
MIEI = ('A019_Lazeena', 'B024_Artegal', 'B027_Sasha', 'B073_Goodscrafter', 'B074_Healer', 'B075_Weaponsmith',
        'B076_Foodmaker', 'A047_Heftimus')

# Le traduzioni delle voci nuove: (msgctxt, msgid) -> msgstr. Al "voi"; niente "E'" maiuscola accentata, "..." in
# tre punti (traduzione/glossario.md); i gargoyle all'infinito come nella traduzione dei loro dialoghi
# ("nobile creatura", "artigiano"); le parole chiave prima italiane, poi inglesi.
T = {
    # --- Artegal (B024)
    ('B024_Artegal|parole', 'laze,dove'): 'laze,colo,dove',
    ('B024_Artegal', '"Tell my Dove..." he murmurs.'): '"Dite alla mia Colomba..." mormora.',
    ('B024_Artegal', 'His eyes clear for a moment.'): 'Per un istante gli occhi gli si schiariscono.',
    ('B024_Artegal', '\n\n"Lazeena... my Dove... She waits for me in Britain."'):
        '\n\n"Lazeena... la mia Colomba... Mi aspetta a Britain."',
    ('B024_Artegal', '\n\n"Tell her Artegal lives. Tell her I will come home..."'):
        '\n\n"Ditele che Artegal è vivo. Ditele che tornerò a casa..."',
    ('B024_Artegal', '\n\nThen the pain takes him again.'): '\n\nPoi il dolore se lo riprende.',
    # --- Lazeena (A019): la strofa della revisione (PROGETTO_F6.md par. 3.4; critica_fedelta.md par. 5)
    ('A019_Lazeena', 'You tell her of the scarred man in Cove who spoke her name.'):
        "Le raccontate dell'uomo coperto di cicatrici che a Cove ha pronunciato il suo nome.",
    ('A019_Lazeena', '\n\nShe sings.\n\n"He lives! In Cove he lies, by his wounds laid low, '):
        '\n\nCanta.\n\n"Vive! A Cove giace, dal dolore piegato, ',
    ('A019_Lazeena', 'yet home to his Dove he\'ll come, this I know."'):
        'ma un mattino alla sua Colomba sarà ridato."',
    ('A019_Lazeena', '\n\n"Thou hast given me back my song."'): '\n\n"Mi avete ridato la mia canzone."',
    ('A019_Lazeena', 'She smiles. "When his wounds have healed he\'ll come home to me, '):
        'Sorride. "Guarite le ferite, a casa tornerà, ',
    ('A019_Lazeena', 'and together again we shall sing, thou\'lt see."'): 'e insieme a me di nuovo canterà."',
    # --- Sasha (B027)
    ('B027_Sasha|parole', 'arta,arte,laze'): 'arte,arta,laze',
    ('B027_Sasha', 'Sasha nods toward the scarred man.'): "Sasha indica con un cenno l'uomo coperto di cicatrici.",
    ('B027_Sasha', '\n\n"In his pain he calls a woman\'s name... Lazeena, I think."'):
        '\n\n"Nel dolore chiama il nome di una donna... Lazeena, mi pare."',
    # --- il Fabbricante (B073; in italiano l'Artigiano)
    ('B073_Goodscrafter|parole', 'cont,pass,dili,prin'): 'cont,pass,dili,prin',
    ('B073_Goodscrafter', '"To be crafting again, as you see, noble one."'):
        '"Essere tornato a fabbricare, come vedete, nobile creatura."',
    ('B073_Goodscrafter', '"To have thought it too late for me. To have been wrong."'):
        '"Avere creduto che per me fosse troppo tardi. Essermi sbagliato."',
    ('B073_Goodscrafter', '"To grieve still for my family. But to blame you no longer."'):
        '"Piangere ancora la mia famiglia. Ma non incolparvi più."',
    ('B073_Goodscrafter', '\n\n"And to have a reason to make @goods again."'):
        '\n\n"E avere di nuovo un motivo per fabbricare @manufatti."',
    ('B073_Goodscrafter', '"To wish you a safe journey, noble one."\n'): '"Augurarvi buon viaggio, nobile creatura."\n',
    ('B073_Goodscrafter', 'You tell him what the three statues taught you: that control begins with oneself, that '
                          'passion must be directed, that diligence needs a goal.'):
        'Gli raccontate che cosa vi hanno insegnato le tre statue: che il Controllo comincia da se stessi, che la '
        'Passione va diretta, che la Diligenza ha bisogno di una meta.',
    ('B073_Goodscrafter', '\n\nThe gargoyle is silent for a long while.'): '\n\nIl gargoyle resta a lungo in silenzio.',
    ('B073_Goodscrafter', '\n\n"To have heard such words from the weaponsmith, and to have scorned them."'):
        '\n\n"Avere udito parole simili dall\'armaiolo, e averle disprezzate."',
    ('B073_Goodscrafter', '\n\n"To hear them now from the one I blamed..."'):
        '\n\n"Udirle ora proprio dall\'essere che incolpavo..."',
    ('B073_Goodscrafter', '\n\nHe looks at his idle claws. "To feel them remember their craft."'):
        '\n\nSi guarda gli artigli inerti. "Sentirli ricordare il loro mestiere."',
    ('B073_Goodscrafter', '"To have my craft again, noble one. To keep your words close."'):
        '"Avere di nuovo il mio mestiere, nobile creatura. Custodire le vostre parole."',
    # --- il contorno: Guaritore, Armaiolo, Cuoco
    ('B074_Healer', '"The goodscrafter? To see him at work again, and to be glad of it."'):
        '"L\'artigiano? Vederlo di nuovo al lavoro, ed esserne lieto."',
    ('B075_Weaponsmith', '"The goodscrafter? To admit that he honors my late master\'s memory now."'):
        '"L\'artigiano? Ammettere che ora onora la memoria del mio defunto maestro."',
    ('B075_Weaponsmith', '"To have called him a dishonor. To call him so no longer."'):
        '"Averlo chiamato un disonore. Non chiamarlo più così."',
    ('B076_Foodmaker', '"The goodscrafter? To have cooked his first meal in a month!" the huge gargoyle laughs.'):
        '"L\'artigiano? Avergli cucinato il primo pasto da un mese a questa parte!" ride l\'enorme gargoyle.',
    # --- Heftimus (A047): l'obolo
    ('A047_Heftimus', '\n\nHe bites one of the coins, then looks at you a long while.'):
        '\n\nMorde una delle monete, poi vi guarda a lungo.',
    ('A047_Heftimus', '\n\n"Most folk toss old Heftimus a coin an\' hurry on. Ye\'ve a big heart, matey."'):
        '\n\n"I più gettano una moneta al vecchio Heftimus e tirano dritto. Voi avete un gran cuore, compare."',
}


def traduzioni():
    return dict(T)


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


def main():
    progetto = '--progetto' in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    out = PO if progetto else (args[0] if args else None)
    if not out:
        sys.exit(__doc__)
    old = u6po.read(PO)
    prima = u6po.read(PRIMA)
    estratte = estrai()
    # le voci di oggi per listato, nel loro ordine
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
    nuove, mancano, ritradotte, ritoccate, altrui = [], [], [], [], []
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
                if k in T and o.msgstr != T[k]:
                    if k in prima:
                        ritradotte.append(e)        # una voce di prima della F6.4: non la tocco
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
    # voci di listati che l'estrazione non ha visto (non dovrebbe succedere): restano, in fondo
    visti = set(ordine)
    orfane = [e for s, ve in vecchie.items() if s not in visti for e in ve]
    entries += orfane
    chiavi = {(e.ctxt, e.msgid) for e in entries}
    tolte = [k for k in old if k not in chiavi and k in prima]        # voci di prima della F6.4 sparite
    sostituite = [k for k in old if k not in chiavi and k not in prima]   # voci di questo lavoro riscritte
    inutili = [k for k in T if k not in chiavi]
    print('radice %s' % ROOT)
    print('voci nel catalogo: %d (prima %d)' % (len(entries), len(old)))
    print('voci nuove di questo lavoro: %d' % len(nuove))
    for e in nuove:
        print('  +', e.ctxt, repr(e.msgid[:70]))
    for e in ritoccate:
        print('  RITOCCATA (voce di questo lavoro)', e.ctxt, repr(e.msgid[:70]))
    for k in sostituite:
        print('  SOSTITUITA (voce non piu\' in nessun listato, non di prima della F6.4)', k[0], repr(k[1][:70]))
    if altrui:
        print('voci nuove nei listati di ALTRI lavori, lasciate ai loro script: %d (%s)'
              % (len(altrui), ', '.join(sorted({base(e.ctxt) for e in altrui}))))
    for e in orfane:
        print('  ORFANA (listato non estratto, voce lasciata)', e.ctxt, repr(e.msgid[:70]))
    for e in mancano:
        print('  SENZA TRADUZIONE', e.ctxt, repr(e.msgid[:70]))
    for k in tolte:
        print('  TOLTA (voce di prima della F6.4 non piu\' in nessun listato)', k[0], repr(k[1][:70]))
    for k in inutili:
        print('  TRADUZIONE SENZA VOCE', k[0], repr(k[1][:70]))
    for e in ritradotte:
        print('  GIA\' PRESENTE CON UN\'ALTRA TRADUZIONE', e.ctxt, repr(e.msgid[:70]))
    if progetto and (tolte or inutili or ritradotte or orfane or [e for e in mancano if e.msgid.strip()]):
        sys.exit('non scrivo traduzione/dialoghi.po: il confronto non e\' pulito')
    u6po.write(out, entries, 'CONVERSE.A CONVERSE.B')
    print('scritto', out)


if __name__ == '__main__':
    main()
