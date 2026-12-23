"""Cio' che i generatori delle fasi (dati_f61.py ... dati_r4.py) hanno in comune: dove sta il progetto, e come le loro
voci entrano nei dati del sito.

La regola: **i testi li possiede il sito.** Titoli, passi, indizi, riassunti, livelli di spoiler e condizioni si
scrivono e si correggono a mano in mappa/web/dati/; quelli che si leggono dentro i generatori sono la prima stesura
(al «tu», di prima dell'onda 3) e non tornano mai nel sito. Un generatore riscrive solo cio' che ricava dai file di
oggi, i campi DERIVATI: `fonte` (le righe dei listati e di dialoghi.po) e `battuta` (la frase italiana del gioco). Se
una fonte finisce con «; esclusione: …», la nota di chi ha scritto a mano l'escluso_se del passo, quella coda resta. Se
invece non torna una parte che decide quando una voce scatta (STRUTTURA: condizione, PNG, bit...) lo dice, e non la
tocca. Una voce che nel sito non c'e' piu' ferma il generatore: si rimette a mano, o si toglie dal suo piano.
"""
import copy
import json
import os
import sys

FASI = os.path.dirname(os.path.abspath(__file__))
PROGETTO = os.path.abspath(os.path.join(FASI, '..', '..', '..'))
INGRESSI = os.path.join(FASI, 'ingressi')
WEB = os.path.join(PROGETTO, 'mappa', 'web')
MOD = os.path.join(PROGETTO, 'mod', 'converse')
SRC = os.path.join(PROGETTO, 'src', 'converse')
PO = os.path.join(PROGETTO, 'traduzione', 'dialoghi.po')

DERIVATI = ('fonte', 'battuta')
ESCLUSIONE = '; esclusione: '
STRUTTURA = ('condizione', 'npc', 'bit', 'passo', 'missione', 'solo_se', 'soglia', 'si_rispegne', 'sempre')

for _c in ('tools', os.path.join('mappa', 'strumenti')):
    if os.path.join(PROGETTO, _c) not in sys.path:
        sys.path.insert(0, os.path.join(PROGETTO, _c))


def carica(nome, web=WEB):
    with open(os.path.join(web, 'dati', nome), encoding='utf-8') as f:
        return json.load(f)


def ingresso(nome):
    with open(os.path.join(INGRESSI, nome), encoding='utf-8') as f:
        return json.load(f)


def servono_i_listati():
    """I listati dell'originale non sono nel repository: li scrive u6it.py extract dal gioco in ul6/."""
    if not os.path.isdir(SRC):
        sys.exit('mancano i listati di src/converse/: prima «python3 tools/u6it.py extract» (vuole il gioco in ul6/)')


def con_la_coda(prima, dopo):
    """La fonte nuova con la nota sull'esclusione che la fonte di oggi ha in fondo."""
    i = (prima or '').find(ESCLUSIONE)
    return dopo + prima[i:] if i >= 0 and ESCLUSIONE not in dopo else dopo


def _voci_catalogo(cat):
    for q in cat['quest']:
        for p in q['passi']:
            yield 'passo %s/%s' % (q['id'], p['id']), p
    for t in cat['traguardi']:
        yield 'traguardo ' + t['id'], t


def _voci(nome, dati):
    if nome == 'catalogo.json':
        return dict(_voci_catalogo(dati))
    if nome == 'indizi.json':
        return {'indizio ' + k: v for k, v in dati.items() if isinstance(v, dict)}
    return {'reazione ' + r['id']: r for r in dati['reazioni']}


def fondi(nome, oggi, nuovo):
    """I dati di oggi coi soli campi DERIVATI presi da quelli nuovi. Rende (dati, cambi, avvisi, mancano): i cambi sono
    (voce, campo, prima, dopo); mancano le voci del generatore che nel sito non ci sono."""
    fuori = copy.deepcopy(oggi)
    nostre, loro = _voci(nome, fuori), _voci(nome, nuovo)
    cambi, avvisi, mancano = [], [], []
    for chi, n in loro.items():
        v = nostre.get(chi)
        if v is None:
            mancano.append('%s: %s non c\'e\'' % (nome, chi))
            continue
        for campo in DERIVATI:
            # battuta null: la traduzione manca, si tiene quella che c'e' (il generatore lo dice nei suoi avvisi)
            dopo = n.get(campo)
            if campo == 'fonte' and dopo is not None:
                dopo = con_la_coda(v.get(campo), dopo)
            if dopo is not None and v.get(campo) != dopo:
                cambi.append((chi, campo, v.get(campo), dopo))
                v[campo] = dopo
        for campo in STRUTTURA:
            if campo in n and v.get(campo) != n[campo]:
                avvisi.append('%s, %s: nel sito %s, dai listati %s' % (
                    chi, campo, json.dumps(v.get(campo), ensure_ascii=False), json.dumps(n[campo], ensure_ascii=False)))
    return fuori, cambi, avvisi, mancano


def in_testo(nome, dati):
    """Il file com'e' scritto oggi: rientro di uno spazio, catalogo.json senza l'a capo in fondo."""
    return json.dumps(dati, ensure_ascii=False, indent=1) + ('' if nome == 'catalogo.json' else '\n')


def concludi(nuovi, web, scrivi, avvisi=()):
    """Fonde nuovi ({nome del file: dati}) nel sito e dice che cosa cambia; con scrivi li scrive (ogni file tutto
    insieme). Esce con 0 se e' gia' cosi' o se ha scritto, 1 se una voce manca o qualcosa resta da scrivere."""
    testi, da_scrivere, mancano = {}, 0, []
    avvisi = list(avvisi)
    for nome, nuovo in nuovi.items():
        dati, cambi, a, m = fondi(nome, carica(nome, web), nuovo)
        avvisi += a
        mancano += m
        for chi, campo, prima, dopo in cambi:
            print('%s, %s:\n  prima: %s\n  dopo:  %s' % (chi, campo, prima, dopo))
        testi[nome] = in_testo(nome, dati) if cambi else None
        da_scrivere += len(cambi)
    for x in avvisi:
        print('AVVISO: ' + x)
    if mancano:
        for x in mancano:
            print('ERRORE: ' + x)
        print('non scrivo niente: le voci che mancano si rimettono a mano (o si tolgono dal piano del generatore)')
        return 1
    for nome, t in testi.items():
        if t is None:
            print('%s: gia\' cosi\'' % nome)
            continue
        p = os.path.join(web, 'dati', nome)
        if scrivi:
            tmp = p + '.tmp'
            with open(tmp, 'w', encoding='utf-8') as f:
                f.write(t)
            os.replace(tmp, p)
        print('%s: %s' % (nome, 'scritto' if scrivi else 'da scrivere'))
    return 1 if da_scrivere and not scrivi else 0
