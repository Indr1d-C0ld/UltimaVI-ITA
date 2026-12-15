#!/usr/bin/env python3
"""Controllo qualita' dei cataloghi dei dialoghi.

  qa.py FILE.po [FILE.po...]     errori ed avvisi; esce con 1 se ci sono errori

Le regole vengono dai collaudi nel gioco e dal glossario.
"""
import collections
import os
import re
import sys

import u6po

ACCENTED = set('àèéìòù')
SLOTS = set('[]_{|=')                 # glifi diventati lettere accentate
PLACEHOLDER = re.compile(r'\$[A-Z0-9]|#[0-9]')
AT_WORD = re.compile(r'@([A-Za-zàèéìòù\']+)')


def accettati_tsv():
    """(contesto, inizio del msgid) degli avvisi accettati, da traduzione/qa_accettati.tsv."""
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'traduzione', 'qa_accettati.tsv')
    out = []
    if os.path.exists(p):
        for riga in open(p, encoding='utf-8'):
            if riga.strip() and not riga.startswith('#'):
                c, m = riga.rstrip('\n').split('\t')[:2]
                out.append((c, m.replace('\\n', '\n')))
    return out


ACCETTATI = accettati_tsv()


def edges(s):
    m = re.match(r'^[\n *]*', s).group(), re.search(r'[\n *]*$', s).group()
    return m


def has_letters(s):
    return re.search(r'[A-Za-z]{2}', s) is not None


def check(entries):
    """entries: {(ctxt, msgid): Entry}. Restituisce (errori, avvisi)."""
    err, warn = [], []
    accettati = set()
    keywords = collections.defaultdict(list)   # sid -> chiavi tradotte (o originali)
    atwords = []                               # (sid, parola, ctxt)

    for (ctxt, msgid), e in entries.items():
        sid, _, kind = ctxt.partition('|')
        t = e.msgstr
        where = '%s %r' % (ctxt, msgid[:50])
        # un avviso gia' esaminato e accettato in traduzione/qa_accettati.tsv non si ripete (gli errori si')
        if any(ctxt == c and msgid.startswith(m) for c, m in ACCETTATI):
            accettati.add(where)
        if kind == 'parole':
            keys = (t or msgid).split(',')
            keywords[sid] += keys
            if t:
                if any(c in ACCENTED or c.isupper() or c == ' ' for c in t):
                    err.append('%s: parole chiave senza accenti, maiuscole o spazi: %r' % (where, t))
                # il motore confronta senza badare a maiuscole e minuscole (ConverseInterpret::check_keywords)
                missing = [k for k in msgid.split(',') if not any(k.lower().startswith(n.lower()) for n in keys if n)]
                if missing:
                    warn.append('%s: mancano le chiavi originali %s' % (where, missing))
            continue
        if not t:
            if has_letters(msgid) and kind != 'nome':
                err.append('%s: non tradotta' % where)
            if kind == 'nome' and '_' in msgid:
                err.append('%s: il nome contiene "_" (a schermo diventa "ò"): va tradotto' % where)
            continue
        for ch in sorted(set(t)):
            if ord(ch) >= 0x80 and ch not in ACCENTED:
                err.append('%s: carattere %r non disponibile (per la È usare "E\'")' % (where, ch))
            if ch in SLOTS:
                err.append('%s: %r a schermo diventa una lettera accentata' % (where, ch))
        if kind == 'tasti':
            if msgid == 'yn' and not ('s' in t and 'n' in t):
                err.append('%s: servono "s" e "n" (consigliato "sny")' % where)
            continue
        if kind == 'tabella':
            if any(c in ACCENTED for c in t[:4]):
                warn.append('%s: voce di tabella con accento nelle prime 4 lettere (non digitabile)' % where)
            continue
        a, b = sorted(PLACEHOLDER.findall(msgid)), sorted(PLACEHOLDER.findall(t))
        if a != b:
            extra = collections.Counter(b) - collections.Counter(a)
            lost = collections.Counter(a) - collections.Counter(b)
            if extra or set(lost) - {'$T'}:
                err.append('%s: segnaposto diversi %s -> %s' % (where, a, b))
        if edges(msgid) != edges(t) and 'u6-fix' not in e.flags:
            err.append('%s: a capo/spazi/asterischi iniziali o finali diversi' % where)
        if t.count('*') != msgid.count('*'):
            warn.append('%s: numero di "*" (attesa tasto) diverso' % where)
        if msgid.count('"') % 2 == 0 and t.count('"') % 2:
            warn.append('%s: virgolette spaiate' % where)
        if len(t) > 3 * len(msgid) + 20:
            warn.append('%s: traduzione molto piu\' lunga dell\'originale' % where)
        for w in AT_WORD.findall(t):
            atwords.append((sid, w, where))

    for sid, w, where in atwords:
        base = w.lower().translate(str.maketrans('àèéìòù', 'aeeiou'))
        keys = [k.strip() for k in keywords.get(sid, []) if k.strip() and k != '*']
        if not any(base.startswith(k) for k in keys):
            warn.append('%s: @%s non corrisponde a nessuna parola chiave dell\'NPC' % (where, w))
    warn = [w for w in warn if not any(w.startswith(a + ':') for a in accettati)]
    return err, warn


def main():
    entries = {}
    for path in sys.argv[1:]:
        entries.update(u6po.read(path))
    err, warn = check(entries)
    for w in warn:
        print('AVVISO', w)
    for e in err:
        print('ERRORE', e)
    done = sum(1 for e in entries.values() if e.msgstr)
    print('%d voci, %d tradotte; %d errori, %d avvisi' % (len(entries), done, len(err), len(warn)))
    sys.exit(1 if err else 0)


if __name__ == '__main__':
    main()
