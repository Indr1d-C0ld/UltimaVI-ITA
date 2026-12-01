#!/usr/bin/env python3
"""F6.8, la colletta di Fentrissa (copia del 15/10/2026 da f68/fentrissa/, per l'allineamento di NEW di 0): prove con l'interprete dei listati (tools/u6interp.py), listato della mod
(mod/converse/B022_Fentrissa.u6s, la condizione di L011 «8 VAR 23 VAR LE») e, per confronto, l'originale
(src/converse/B022_Fentrissa.u6s:219, «LT»), coi due motori (--motore dos e scummvm).

Per ogni compagnia da 1 a 8 membri (Avatar, Dupre, Shamino, Iolo, Julia, Jaana, Katrina, Mariah) e per ogni modo di
distribuire l'oro, una conversazione «ship» o «skif», il numero di chi compra (il primo o l'ultimo; con l'Avatar solo
Fentrissa non chiede «Chi di voi?») e «y». Il mondo dopo la conversazione (--salva-mondo) da' l'oro di ciascuno,
sciolto e nelle borse; gli eventi (--json) l'atto ceduto e la risposta.

Che cosa deve tornare:
  - colletta che non basta: ciascuno riha' le monete che aveva, per numero (NEW le rende sciolte, anche quelle che
    stavano in una borsa); a chi ne aveva 0 non ne da' nessuna, coi due motori (NEW di 0 monete, allineato il
    15/10/2026: tools/README.md, «L'interprete dei listati»). Il conteggio a parte «ok salvo +1» resta per un
    interprete di prima: con quello della F6.8 e --motore scummvm erano 27 prove della mod;
  - colletta che basta: l'oro in tutto cala del prezzo esatto, i membri pagano in ordine (tutto chi viene prima di
    chi chiude la colletta, il resto quello), l'atto va a chi l'ha chiesto, Fentrissa dice «Sail her straight.».

    python3 prove_interprete.py            # tutte le prove, riassunto e esito (0 se la mod passa tutto)
    python3 prove_interprete.py -v         # una riga per prova
"""
import json
import os
import subprocess
import sys
import tempfile

PROGETTO = '/data/claude/ultima6'
U6I = os.path.join(PROGETTO, 'tools/u6interp.py')
MEMBRI = [1, 2, 3, 4, 67, 62, 97, 33]
NOMI = {1: 'Avatar', 2: 'Dupre', 3: 'Shamino', 4: 'Iolo', 67: 'Julia', 62: 'Jaana', 97: 'Katrina', 33: 'Mariah'}
PREZZO = {'ship': 350, 'skif': 25}
ATTO = {'ship': 1, 'skif': 128}      # la qualita' del primo atto della tabella L014 (src/converse/B022_Fentrissa.u6s:228)


def distribuzioni(n):
    """(nome, oro sciolto per membro, oro nelle borse per membro, parola) per una compagnia di n membri."""
    out = []
    # non basta: poco oro a tutti, l'ultimo con monete (il caso del difetto)
    out.append(('poco, l\'ultimo con monete', [10] * (n - 1) + [50], [0] * n, 'ship'))
    # non basta: lo scenario della F6.6 (Avatar 100, Dupre 100, Shamino 0, Iolo 50) allungato con 20 a testa
    base = [100, 100, 0, 50] + [20] * 4
    out.append(('F6.6 allungato', base[:n], [0] * n, 'ship'))
    # non basta: l'oro dell'ultimo e di un altro nelle borse
    borse = [0] * n
    borse[-1] = 30
    if n > 1:
        borse[0] = 15
    out.append(('poco, oro nelle borse', [5] * n, borse, 'ship'))
    # non basta: nessuno ha monete
    out.append(('nessuno ha monete', [0] * n, [0] * n, 'ship'))
    # non basta per un soffio: in tutto 349
    s = [349 // n] * n
    s[-1] += 349 - sum(s)
    out.append(('349 su 350', s, [0] * n, 'ship'))
    # basta: in tutto 350 esatti, l'ultimo chiude la colletta
    s = [350 // n] * n
    s[-1] += 350 - sum(s)
    out.append(('350 esatti', s, [0] * n, 'ship'))
    # basta: ognuno 100, la colletta si chiude prima dell'ultimo (con 4 o piu' membri)
    out.append(('100 a testa', [100] * n, [0] * n, 'ship'))
    # basta: l'Avatar da solo
    out.append(('l\'Avatar paga tutto', [400] + [7] * (n - 1), [0] * n, 'ship'))
    # basta: con l'oro nelle borse
    out.append(('basta con le borse', [40] * n, [60] * n, 'ship'))
    # la scialuppa da 25: non basta e basta
    out.append(('scialuppa, non basta', [2] * (n - 1) + [3], [0] * n, 'skif'))
    out.append(('scialuppa, basta', [6] * n, [0] * n, 'skif'))
    return out


def oro_di(mondo):
    """{attore: (sciolto, borse)} dal mondo scritto da --salva-mondo."""
    out = {}
    for a, o, q, n in mondo.get('oggetti', []):
        if o == 88:
            s, b = out.get(a, (0, 0))
            out[a] = (s + n, b)
    for v in mondo.get('borse', []):
        a, o, q, n = v[:4]
        if o == 88:
            s, b = out.get(a, (0, 0))
            out[a] = (s, b + n)
    return out


def corri(originale, motore, comp, sciolto, borse, parola, chi):
    oro = ','.join('%d:%d' % (a, x) for a, x in zip(comp, sciolto))
    args = [sys.executable, U6I, 'B022_Fentrissa', '--compagnia', ','.join(map(str, comp)), '--oro', oro,
            '--motore', motore]
    b = ','.join('%d:88x%d' % (a, x) for a, x in zip(comp, borse) if x)
    if b:
        args += ['--borsa', b]
    risposte = [parola] + ([] if len(comp) == 1 else [str(chi)]) + ['y']
    args += ['--risposte', ','.join(risposte)]
    if originale:
        args.append('--originale')
    with tempfile.TemporaryDirectory() as t:
        mj = os.path.join(t, 'm.json')
        r = subprocess.run(args + ['--json', '--salva-mondo', mj], capture_output=True, text=True, timeout=120)
        if r.returncode:
            raise SystemExit('u6interp: %s\n%s' % (' '.join(args), r.stderr))
        ev = json.loads(r.stdout)
        mondo = json.load(open(mj))
    return ev, mondo, args


def verifica(comp, sciolto, borse, parola, chi, ev, mondo):
    """(esito, note): esito 'ok', 'ok+1' (ok, salvo la moneta in piu' di NEW 0) o 'NO'."""
    prima = {a: s + b for a, s, b in zip(comp, sciolto, borse)}
    dopo = {a: sum(oro_di(mondo).get(a, (0, 0))) for a in comp}
    testi = ''.join(e[2] for e in ev['eventi'] if e[0] == 'text')
    tot = sum(prima.values())
    prezzo = PREZZO[parola]
    note = []
    if tot < prezzo:
        if 'hasn\'t enough money' not in testi:
            return 'NO', ['manca «hasn\'t enough money»']
        manca = prezzo - tot
        if ('%d gold piece' % manca) not in testi:
            note.append('il «short» non dice %d' % manca)
        piu = []
        for a in comp:
            if dopo[a] == prima[a]:
                continue
            if prima[a] == 0 and dopo[a] == 1:
                piu.append(NOMI[a])
                continue
            note.append('%s da %d a %d' % (NOMI[a], prima[a], dopo[a]))
        if note:
            return 'NO', note
        return ('ok+1' if piu else 'ok'), (['+1 a ' + ', '.join(piu)] if piu else [])
    # basta
    if 'Sail her straight' not in testi:
        return 'NO', ['manca «Sail her straight»']
    if sum(dopo.values()) != tot - prezzo:
        note.append('in tutto %d, attese %d' % (sum(dopo.values()), tot - prezzo))
    resto = prezzo
    for a in comp:
        paga = min(prima[a], resto)
        resto -= paga
        if dopo[a] != prima[a] - paga:
            note.append('%s da %d a %d (doveva pagare %d)' % (NOMI[a], prima[a], dopo[a], paga))
    compratore = comp[chi - 1]
    atti = [(a, q) for a, o, q, n in mondo.get('oggetti', []) + [v[:4] for v in mondo.get('borse', [])] if o == 149]
    if (compratore, ATTO[parola]) not in atti:
        note.append('l\'atto 149/%d non e\' di %s (atti: %s)' % (ATTO[parola], NOMI[compratore], atti))
    return ('NO' if note else 'ok'), note


def main(argv):
    verboso = '-v' in argv
    righe = []
    conta = {}
    fallite_mod = 0
    orig_inattese = []
    for originale in (False, True):
        for motore in ('dos', 'scummvm'):
            for n in range(1, 9):
                comp = MEMBRI[:n]
                for nome, sciolto, borse, parola in distribuzioni(n):
                    for chi in sorted({1, n}):
                        ev, mondo, args = corri(originale, motore, comp, sciolto, borse, parola, chi)
                        esito, note = verifica(comp, sciolto, borse, parola, chi, ev, mondo)
                        k = ('originale' if originale else 'mod', motore)
                        c = conta.setdefault(k, {'ok': 0, 'ok+1': 0, 'NO': 0})
                        c[esito] += 1
                        if esito == 'NO' and not originale:
                            fallite_mod += 1
                        if originale:
                            # l'originale deve sbagliare esattamente quando la colletta non basta, i membri sono
                            # almeno due e l'ultimo aveva monete: e solo all'ultimo
                            tot = sum(sciolto) + sum(borse)
                            atteso = tot < PREZZO[parola] and n >= 2 and sciolto[-1] + borse[-1] > 0
                            solo_ultimo = all(x.startswith(NOMI[comp[-1]] + ' da ') for x in note) if esito == 'NO' else True
                            if (esito == 'NO') != atteso or not solo_ultimo:
                                orig_inattese.append((n, chi, nome, esito, note))
                        riga = '%-9s %-7s n=%d chi=%d %-28s %-4s %-4s %s' % (
                            k[0], motore, n, chi, nome, parola, esito, '; '.join(note))
                        righe.append(riga)
                        if verboso or (esito == 'NO' and not originale):
                            print(riga)
    print()
    for k, c in conta.items():
        print('%-9s %-7s  ok %3d   ok salvo +1 (NEW di 0) %3d   NO %3d' % (k[0], k[1], c['ok'], c['ok+1'], c['NO']))
    # l'originale: quali casi fallisce (dovrebbero essere solo le collette che non bastano con n >= 2 e
    # l'ultimo con monete)
    no_orig = [r for r in righe if r.startswith('originale') and ' NO ' in r]
    print('\noriginale, prove fallite: %d (prime cinque):' % len(no_orig))
    for r in no_orig[:5]:
        print('  ' + r)
    print('originale, esiti diversi dall\'atteso (il difetto: solo l\'ultimo, solo se non basta, n >= 2, con monete): %d %s'
          % (len(orig_inattese), orig_inattese[:5]))
    print('\nESITO: %s' % ('la mod passa tutte le prove' if not fallite_mod else '%d prove della mod fallite' % fallite_mod))
    return 1 if fallite_mod or orig_inattese else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
