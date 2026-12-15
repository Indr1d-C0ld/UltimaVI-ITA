"""Lettura/scrittura minimale di cataloghi gettext .po (UTF-8)."""
import re


class Entry:
    __slots__ = ('ctxt', 'msgid', 'msgstr', 'comments', 'flags')

    def __init__(self, ctxt, msgid, msgstr='', comments=(), flags=()):
        self.ctxt, self.msgid, self.msgstr = ctxt, msgid, msgstr
        self.comments, self.flags = list(comments), list(flags)


def _q(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\t', '\\t') + '"'


_UNQ = {'n': '\n', 't': '\t', '"': '"', '\\': '\\'}


def _esc(m):
    c = m.group(1)
    if c not in _UNQ:
        raise ValueError('sequenza \\%s non ammessa (solo \\n, \\t, \\" e \\\\)' % c)
    return _UNQ[c]


def _uq(s):
    s = s.strip()
    if not (s.startswith('"') and s.endswith('"')) or len(s) < 2:
        raise ValueError('stringa .po non valida: %r' % s)
    return re.sub(r'\\(.)', _esc, s[1:-1])


def write(path, entries, header=''):
    with open(path, 'w', encoding='utf-8') as f:
        f.write('msgid ""\nmsgstr ""\n"Content-Type: text/plain; charset=UTF-8\\n"\n')
        if header:
            f.write('"X-U6-Source: %s\\n"\n' % header)
        f.write('\n')
        for e in entries:
            for c in e.comments:
                f.write('#. %s\n' % c)
            if e.flags:
                f.write('#, %s\n' % ', '.join(e.flags))
            f.write('msgctxt %s\nmsgid %s\nmsgstr %s\n\n' % (_q(e.ctxt), _q(e.msgid), _q(e.msgstr)))


def read(path):
    """Restituisce {(ctxt, msgid): Entry}, esclusa l'intestazione.

    Regge anche i .po scritti da altri programmi (Poedit, un editor di testo): voci senza riga vuota in mezzo,
    fine riga CRLF, BOM. Una voce doppia (stesso contesto e stesso msgid) e' un errore."""
    out = {}
    cur = {}
    field = None
    comments, flags = [], []
    where = {}
    riga_msgid = 0
    ln = 0

    def flush():
        nonlocal cur, comments, flags
        if 'msgid' in cur and cur['msgid']:
            e = Entry(cur.get('msgctxt', ''), cur['msgid'], cur.get('msgstr', ''), comments, flags)
            key = (e.ctxt, e.msgid)
            if key in out:
                raise ValueError('voce doppia (gia\' alla riga %d): msgctxt %r, msgid %r'
                                 % (where[key], e.ctxt, e.msgid[:60]))
            out[key] = e
            where[key] = riga_msgid
        cur, comments, flags = {}, [], []

    with open(path, encoding='utf-8-sig') as f:
        for ln, line in enumerate(f, 1):
            line = line.rstrip('\r\n')
            try:
                if not line.strip():
                    flush()
                    field = None
                elif line.startswith('#'):
                    # un commento dopo una voce completa apre la voce dopo
                    if 'msgstr' in cur:
                        flush()
                        field = None
                    if line.startswith('#.'):
                        comments.append(line[2:].strip())
                    elif line.startswith('#,'):
                        flags += [x.strip() for x in line[2:].split(',')]
                elif line.startswith('"'):
                    if field is None:
                        raise ValueError('riga di continuazione senza msgid o msgstr prima')
                    cur[field] += _uq(line)
                else:
                    field, _, rest = line.partition(' ')
                    # msgctxt o msgid dopo una voce completa: e' la voce dopo, anche senza riga vuota in mezzo
                    if field in ('msgctxt', 'msgid') and ('msgid' in cur or field in cur):
                        flush()
                    if field == 'msgid':
                        riga_msgid = ln
                    cur[field] = _uq(rest)
            except (ValueError, KeyError) as e:
                raise ValueError('%s:%d: %s' % (path, ln, e))
    try:
        flush()
    except ValueError as e:
        raise ValueError('%s:%d: %s' % (path, ln, e))
    return out
