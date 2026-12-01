#!/usr/bin/env python3
"""F6.6, i traguardi delle botteghe (D41 a): le condizioni 'conteggio' si possono soddisfare giocando?

Per ogni personaggio nominato dalle condizioni dei traguardi delle botteghe in mappa/web/dati/traguardi_nuovi.json
(acquisti, vendite, locande, oro_speso, con la loro k1) fa girare il suo listato (mod/converse/ se c'e', altrimenti
src/converse/) con l'interprete del progetto (tools/u6interp.py), nei mondi di prova dell'interprete, e trasforma
cio' che il dialogo fa negli eventi che la nostra ScummVM scrive nel registro (studio/TELEMETRIA.md §3):
  - DELETE -> 'scambio' 'tolto' con la quantita' tolta davvero (U6OP_DELETE, tel_exchange: niente evento con 0);
  - NEW    -> 'scambio' 'nuovo' (op_create_new);
  - GIVE   -> 'scambio' 'passato' con 'da' (U6OP_GIVE);
  - SLEEP  -> 'locanda' con png (U6OP_SLEEP);
  - ADDKARMA, SUBKARMA -> 'karma' (contano solo per i progressivi);
poi li passa ad aggregati.contributi() (mappa/aggregati.py), la stessa funzione che il cronista usa per il cubo, con la
compagnia del mondo come compagnia del momento. Dice, per personaggio, se almeno un percorso da' la riga della metrica
chiesta con quella k1, le righe del listato da cui nasce, e le monete o gli oggetti in gioco; per gli acquisti, anche se
c'e' un pagamento seguito da una merce che il cubo NON appaia (piu' di VICINO progressivi in mezzo: un acquisto perso).

Uso: python3 verifica_condizioni.py [-v] [--traguardi FILE]   (FILE di serie mappa/web/dati/traguardi_nuovi.json)
Esce con 1 se un personaggio non da' la sua metrica.
"""
import collections
import json
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
PROGETTO = os.path.abspath(os.path.join(QUI, *['..'] * 7))
MAPPA = os.path.join(PROGETTO, 'mappa')
sys.path.insert(0, os.path.join(PROGETTO, 'tools'))
sys.path.insert(0, MAPPA)
import u6interp as U       # noqa: E402
import aggregati as A      # noqa: E402

TRAGUARDI = os.path.join(MAPPA, 'web', 'dati', 'traguardi_nuovi.json')
DI_F66 = 'traguardi_verificati.md §7.1'
LANA = 190


def foglie(c):
    if c.get('tipo') in ('tutte', 'una'):
        for d in c['di']:
            yield from foglie(d)
    elif c.get('tipo') == 'non':
        yield from foglie(c['di'])
    else:
        yield c


def chieste(percorso=TRAGUARDI):
    """{(metrica, png): [id dei traguardi]} dalle condizioni 'conteggio' con k1 dei traguardi della F6.6."""
    out = collections.defaultdict(list)
    for t in json.load(open(percorso, encoding='utf-8')):
        if t.get('fonte') != DI_F66:
            continue
        for f in foglie(t['condizione']):
            if f.get('tipo') != 'conteggio' or 'k1' not in f:
                continue
            for p in (f['k1'] if isinstance(f['k1'], list) else [f['k1']]):
                out[(f['metrica'], int(p))].append(t['id'])
    return out


def eventi_telemetria(evs, png):
    """Gli eventi del registro (tipo, dati, riga del listato) che ScummVM scriverebbe per gli eventi dell'interprete."""
    out = []
    i = 0
    while i < len(evs):
        e = evs[i]
        if e[0] == 'del':
            # ('del', riga, attore, obj, qual, qty, have) e subito dopo ('tolti', riga, attore, obj, tolti, ...)
            tolti = evs[i + 1][4] if i + 1 < len(evs) and evs[i + 1][0] == 'tolti' else 0
            if tolti:
                out.append(('scambio', {'op': 'tolto', 'png': png, 'a': e[2], 'obj': e[3] & 0x3ff, 'q': e[4],
                                        'qta': tolti}, e[1]))
        elif e[0] == 'new':
            out.append(('scambio', {'op': 'nuovo', 'png': png, 'a': e[2], 'obj': e[3] & 0x3ff, 'q': e[4],
                                    'qta': e[5] if e[5] > 1 else 1}, e[1]))
        elif e[0] == 'give':
            # ('give', riga, obj, qual, da, a), poi ('tolti', ...) e ('creati', riga, a, obj, n)
            tolti = evs[i + 1][4] if i + 1 < len(evs) and evs[i + 1][0] == 'tolti' else 0
            if tolti:
                out.append(('scambio', {'op': 'passato', 'png': png, 'a': e[5], 'obj': e[2] & 0x3ff, 'q': e[3],
                                        'qta': tolti, 'da': e[4]}, e[1]))
        elif e[0] == 'sleep':
            out.append(('locanda', {'png': png}, e[1]))
        elif e[0] == 'karma':
            out.append(('karma', {'d': e[2], 'causa': 'dialogo', 'png': png}, e[1]))
        i += 1
    return out


def righe_cubo(tel, membri):
    """Le righe del cubo (metrica, k1, k2, n, somma) dagli eventi, con un Contesto come una sessione del motore; per
    ogni riga anche le righe del listato degli eventi che la fanno nascere."""
    ctx = A.Contesto()
    out = []
    for n, (tipo, d, riga) in enumerate(tel, 1):
        righe = []
        A.contributi({'tipo': tipo, 'd': d, 'n': n, '_membri': membri, 'reale': '2026-10-09T12:00:00'}, ctx, righe)
        for r in righe:
            out.append((r, riga, n))
    return out


def visita(npc):
    path = U.trova_listato(str(npc))
    lst = U.Listato(path)
    mondi = [m for m in U.mondi_di_prova(lst) if m.nome.split('/')[0] in ('base', 'ricco', 'colletta', 'solo')]
    trovate = collections.defaultdict(lambda: {'righe': set(), 'k2': collections.Counter(), 'somma': collections.Counter(),
                                               'mondi': set()})
    pagamenti_persi = []
    for m in mondi:
        segs, info = U.esplora(lst, m, max_input=6, max_domande=2, pota_dopo_oro=True, max_stati=20000)
        membri = list(m.compagnia)
        for s in segs:
            tel = eventi_telemetria(s.events, npc)
            cubo = righe_cubo(tel, membri)
            for (metrica, k1, k2, n, somma, _m), riga, prog in cubo:
                if k1 != str(npc):
                    continue
                v = trovate[metrica]
                v['righe'].add(riga)
                v['k2'][k2] += 1
                v['somma'][somma] += 1
                v['mondi'].add(m.nome)
            # un pagamento al PNG seguito (nello stesso tratto) da una merce non oro alla compagnia, senza 'acquisti'
            pag = [(prog, riga) for (r, riga, prog) in cubo if r[0] == 'oro_speso' and r[1] == str(npc)]
            merci = [(prog, riga) for (r, riga, prog) in cubo if r[0] == 'oggetti_ricevuti' and r[1] == str(npc)]
            acq = {prog for (r, riga, prog) in cubo if r[0] == 'acquisti' and r[1] == str(npc)}
            for pp, pr in pag:
                dopo = [(q, qr) for q, qr in merci if q > pp]
                if dopo and dopo[0][0] not in acq:
                    pagamenti_persi.append((m.nome, pr, dopo[0][1], dopo[0][0] - pp))
    return lst, mondi, trovate, pagamenti_persi


def main():
    dettagli = '-v' in sys.argv
    percorso = TRAGUARDI
    if '--traguardi' in sys.argv:
        percorso = os.path.abspath(sys.argv[sys.argv.index('--traguardi') + 1])
    voglio = chieste(percorso)
    if not voglio:
        print('nessun traguardo della F6.6 (fonte %s) in %s' % (DI_F66, percorso))
        return 1
    nomi = U.nomi_attori()
    per_png = collections.defaultdict(set)
    for (metrica, p) in voglio:
        per_png[p].add(metrica)
    male = 0
    for p in sorted(per_png):
        lst, mondi, trovate, persi = visita(p)
        rel = os.path.relpath(lst.path, PROGETTO)
        for metrica in sorted(per_png[p]):
            v = trovate.get(metrica)
            ok = bool(v)
            extra = ''
            if ok and metrica == 'vendite':
                ok = set(v['k2']) == {str(LANA)}
                extra = ', vende %s' % ', '.join('%s' % U.nome_oggetto(int(x)) for x in sorted(v['k2']))
            elif ok and metrica == 'acquisti':
                extra = ', %d merci diverse' % len(v['k2'])
                if dettagli:
                    extra += ' (%s)' % ', '.join(U.nome_oggetto(int(x)) for x in sorted(v['k2'], key=int))
            elif ok and metrica == 'oro_speso':
                extra = ', pagamenti di %s monete' % ', '.join(str(x) for x in sorted(v['somma'])[:6])
            if not ok:
                male += 1
            print('%-4s %3d %-12s %-10s %s  %s:%s%s  [%s]' % (
                'OK' if ok else 'NO', p, nomi.get(p, '?') if isinstance(nomi, dict) else '', metrica,
                ','.join(voglio[(metrica, p)]), rel, ','.join(str(r) for r in sorted(v['righe'])) if v else '-',
                extra, ', '.join(sorted({x.split('/')[0] for x in v['mondi']})) if v else ', '.join(m.nome for m in mondi)))
        if persi:
            male += 1
            for mn, pr, mr, dist in persi[:5]:
                print('     NO  acquisto perso: pagamento a %s:%d, merce a %d, %d progressivi dopo (mondo %s)'
                      % (rel, pr, mr, dist, mn))
    print('\n%s' % ('tutte le condizioni si possono soddisfare' if not male else '%d problemi' % male))
    return 1 if male else 0


if __name__ == '__main__':
    sys.exit(main())
