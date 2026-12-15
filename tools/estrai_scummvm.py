#!/usr/bin/env python3
"""Estrae le stringhe inglesi del motore ScummVM (C++ e script Lua di Ultima VI)
in traduzione/scummvm.po, precompilando i testi delle scene da narrazione.po.

Le stringhe dell'introduzione e del finale (image_print) non passano di qui:
il builder le ricava da narrazione.po.
"""
import glob
import os
import re

import u6it
import u6po

SCUMMVM = os.path.join(u6it.ROOT, 'scummvm-it')
NUVIE = os.path.join(SCUMMVM, 'engines', 'ultima', 'nuvie')
SCRIPTS = os.path.join(SCUMMVM, 'devtools', 'create_ultima', 'files', 'ultima6', 'scripts')

C_STR = r'"((?:[^"\\]|\\.)*)"'
C_CALL = re.compile(r'\b(display_string|display_fmt_string|print)\s*\(\s*' + C_STR)
LUA_CALL = re.compile(r'\b(print|printl|printfl|printnl)\s*\(\s*' + C_STR)
LUA_CALL_SQ = re.compile(r"\b(print)\s*\(\s*'((?:[^'\\]|\\.)*)'")

C_ESC = {'n': '\n', 't': '\t', '"': '"', '\\': '\\', "'": "'", '0': '\0'}


def c_unescape(s):
    return re.sub(r'\\(x[0-9a-fA-F]{2}|\d{3}|.)',
                  lambda m: chr(int(m.group(1)[1:], 16)) if m.group(1)[0] == 'x'
                  else chr(int(m.group(1))) if m.group(1).isdigit() and len(m.group(1)) == 3
                  else C_ESC.get(m.group(1), m.group(1)), s)


def lua_unescape(s):
    """Escape delle stringhe Lua: \\ddd e' decimale."""
    return re.sub(r'\\(\d{1,3}|.)', lambda m: chr(int(m.group(1))) if m.group(1).isdigit()
                  else C_ESC.get(m.group(1), m.group(1)), s)


def worth(s):
    return re.search(r'[A-Za-z]{2}', s) is not None


def edges(s):
    core = s.strip(' \n')
    if not core:
        return '', s, ''
    i = s.index(core)
    return s[:i], core, s[i + len(core):]


def main():
    found = {}
    for path in sorted(glob.glob(os.path.join(NUVIE, '**', '*.cpp'), recursive=True)):
        rel = os.path.relpath(path, NUVIE)
        for m in C_CALL.finditer(open(path, encoding='latin-1').read()):
            s = c_unescape(m.group(2))
            if worth(s):
                found.setdefault(s, set()).add(rel)
    lua = glob.glob(os.path.join(SCRIPTS, 'u6', '*.lua')) + glob.glob(os.path.join(SCRIPTS, 'common', '*.lua'))
    for path in sorted(lua):
        rel = os.path.relpath(path, SCRIPTS)
        text = open(path, encoding='latin-1').read()
        for m in list(LUA_CALL.finditer(text)) + list(LUA_CALL_SQ.finditer(text)):
            s = c_unescape(m.group(2))
            if worth(s):
                found.setdefault(s, set()).add(rel)

    # testi delle scene (introduzione e finale): letterali di image_print e tabelle
    # di stringhe (domande della zingara); precompilati da narrazione.po dove possibile
    scene = {}
    for name in ('intro.lua', 'ending.lua'):
        text = open(os.path.join(SCRIPTS, 'u6', name), encoding='latin-1').read()
        lits = [m.group(1) for m in re.finditer(r'image_print\([^,]+,\s*' + C_STR, text)]
        lits += [m.group(1) for m in re.finditer(r'^\s*' + C_STR + r',?\s*$', text, re.M)]
        for lit in lits:
            s = lua_unescape(lit)
            if worth(s):
                scene.setdefault(s, set()).add('u6/' + name)
    _, derived = u6it.scummvm_tables(u6it.load_charset())
    back = {v: k for k, v in u6it.NARR_CHARSET.items()}

    entries, reused = [], 0
    for s in sorted(found):
        entries.append(u6po.Entry('motore', s, comments=['in: ' + ', '.join(sorted(found[s]))]))
    for s in sorted(scene):
        e = u6po.Entry('scena', s, comments=['in: ' + ', '.join(sorted(scene[s])),
                                             'font dell\'introduzione: lunghezza libera, niente a capo in piu\''])
        b = derived.get(s.encode('latin-1'))
        if b == b'':
            e.comments.append('FRAMMENTO SUCCESSIVO: lasciare vuoto, il testo italiano sta nel frammento precedente')
        elif b is not None:
            e.msgstr = ''.join(back.get(c, chr(c)) for c in b)
            e.flags = ['fuzzy']
            reused += 1
        entries.append(e)
    u6it.po_merge(os.path.join(u6it.TRAD, 'scummvm.po'), entries, 'motore ScummVM (C++ e Lua)')
    print('%d stringhe, %d testi delle scene precompilati da narrazione.po (marcati fuzzy)' % (len(entries), reused))


if __name__ == '__main__':
    main()
