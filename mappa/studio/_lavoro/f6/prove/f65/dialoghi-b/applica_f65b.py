#!/usr/bin/env python3
"""F6.5, la resurrezione pagata (agente dialoghi-b): scrive i sei listati dei guaritori in mod/converse.

PROGETTO_F6.md par. 3.7 punto 2, decisioni D32 (a) e D53 (a); prove P-B5 (B1-B5) e d1-d5 in
mappa/studio/_lavoro/f6/prove_dos_f60.md par. 3.

Nell'originale il "si'" all'offerta fa
    IF 0 VAR d3:88 OBJCOUNT d4:400 LT EVAL      (il portatore del corpo ha meno di 400 monete?)
    JUMP L018                                   (si': la colletta, L018-L020)
    ELSE
    JUMP L021                                   (no: la resurrezione, senza togliere nulla)
    ENDIF
e RESURRECT non tocca l'oro nei due motori. La correzione mette nel ramo ELSE
    DELETE 0 VAR EVAL d3:88 EVAL d3:0 EVAL d4:400 EVAL
(350 per Stephanie), la stessa forma provata nell'originale con 400 monete (prova d1, build_prova.py:109).

La base: per Tiberius (A026, F6.1) e Tobatha (A081, F5.7) il mod di oggi, cioe' la copia in
f6/prima_f65/mod/converse (identica al mod quando questo lavoro e' cominciato); per gli altri quattro
src/converse. Il commento F6.5 va in testa (dopo i commenti che ci sono gia').

    python3 applica_f65b.py              scrive i sei listati in mod/converse
    python3 applica_f65b.py --controlla  dice se i listati in mod/converse sono quelli che scriverebbe (0 = si')
    python3 applica_f65b.py --out DIR    li scrive in DIR (per guardarli)
"""
import os
import sys

P = '/data/claude/ultima6'
PRIMA = os.path.join(P, 'mappa/studio/_lavoro/f6/prima_f65/mod/converse')
SRC = os.path.join(P, 'src/converse')
MOD = os.path.join(P, 'mod/converse')

# nome, base, prezzo, righe dell'originale (src/converse): IF del controllo, salto a L021, colletta, RESURRECT
GUARITORI = [
    ('A026_Tiberius', PRIMA, 400, 321, 324, (331, 385), 394),
    ('A037_Dargoth', SRC, 400, 291, 294, (301, 355), 364),
    ('A065_Tara', SRC, 400, 325, 328, (335, 387), 396),
    ('A081_Tobatha', PRIMA, 400, 335, 338, (345, 399), 408),
    ('A087_Dezana', SRC, 400, 368, 371, (378, 430), 439),
    ('B049_Stephanie', SRC, 350, 337, 340, (347, 399), 408),
]


def commento(nome, prezzo, r_if, r_jump, colletta, r_res):
    f = 'src/converse/%s.u6s' % nome
    return [
        "; F6.5, la resurrezione pagata (mappa/studio/PROGETTO_F6.md par. 3.7 punto 2, decisioni D32 a e D53 a;",
        ";   prove P-B5 in mappa/studio/_lavoro/f6/prove_dos_f60.md par. 3). Nell'originale chi porta il corpo e ha",
        ";   %d monete era resuscitato gratis: al \"si'\" il controllo OBJCOUNT saltava a L021 senza togliere nulla" % prezzo,
        ";   (%s:%d-%d), e RESURRECT (:%d) non tocca l'oro, nell'originale (prove B1, B4, B5) e in Nuvie" % (f, r_if, r_jump, r_res),
        ";   (core/converse_interpret.cpp:744-770). Pagava solo chi non le aveva, con la colletta (:%d-%d)." % colletta,
        ";   Ora nel ramo ELSE un DELETE di %d monete dal portatore, prima di RESURRECT. OBJCOUNT e DELETE" % prezzo,
        ";   guardano gli stessi posti (inventario, borse anche annidate, l'oro dentro il corpo: B4, B5, A5, d1),",
        ";   quindi si toglie sempre quanto il controllo ha contato. DELETE prende le pile nell'ordine",
        ";   dell'inventario: se il corpo viene prima dell'oro del portatore (il caso normale, raccolto con G va in",
        ";   testa) paga per primo il morto, con l'oro che ha nel corpo, come gia' fa la colletta (d1, d3, d5, sd1,",
        ";   sd5): accettato con la D53 (a). La colletta resta com'e'. Nessun testo nuovo: come nelle cure a",
        ";   pagamento dell'originale, l'oro si toglie senza una riga che lo dica.",
    ]


def corretto(nome, base, prezzo, r_if, r_jump, colletta, r_res):
    righe = open(os.path.join(base, nome + '.u6s'), encoding='latin-1').read().split('\n')
    controllo = '    IF 0 VAR d3:88 OBJCOUNT d4:%d LT EVAL' % prezzo
    i = [k for k, r in enumerate(righe) if r == controllo]
    if len(i) != 1:
        raise SystemExit('%s: il controllo delle %d monete compare %d volte' % (nome, prezzo, len(i)))
    i = i[0]
    atteso = ['    JUMP L018', '    ELSE', '    JUMP L021', '    ENDIF']
    if righe[i + 1:i + 5] != atteso:
        raise SystemExit('%s: dopo il controllo non c\'e\' la forma dell\'originale: %r' % (nome, righe[i + 1:i + 5]))
    righe[i + 3:i + 3] = ['    DELETE 0 VAR EVAL d3:88 EVAL d3:0 EVAL d4:%d EVAL' % prezzo]
    # il commento: dopo la prima riga (nome) e dopo i commenti che ci sono gia'
    j = 1
    while j < len(righe) and righe[j].startswith(';'):
        j += 1
    righe[j:j] = commento(nome, prezzo, r_if, r_jump, colletta, r_res)
    return '\n'.join(righe)


def main(argv):
    controlla = '--controlla' in argv
    out = MOD
    if '--out' in argv:
        out = argv[argv.index('--out') + 1]
        os.makedirs(out, exist_ok=True)
    diversi = 0
    for g in GUARITORI:
        testo = corretto(*g)
        p = os.path.join(out, g[0] + '.u6s')
        if controlla:
            ora = open(p, encoding='latin-1').read() if os.path.exists(p) else None
            ok = ora == testo
            diversi += not ok
            print('%-16s %s' % (g[0], 'uguale' if ok else 'DIVERSO' if ora is not None else 'MANCA'))
        else:
            open(p, 'w', encoding='latin-1').write(testo)
            print('scritto', p)
    return 1 if diversi else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
