"""Script di conversazione di Ultima VI: parser, assemblatore e listato testuale.

Il parser legge i byte con le stesse regole dell'interprete (ricavate da
Nuvie/ScummVM, core/converse_interpret.*). Gli indirizzi assoluti (salti
JUMP e posizioni delle tabelle DATA) diventano etichette, cosi' un testo
tradotto puo' cambiare lunghezza e l'assemblatore ricalcola tutto.
"""
import re
import struct

# --- classificazione dei byte, identica all'interprete ----------------------

VALOPS = {0x81, 0x82, 0x83, 0x84, 0x85, 0x86, 0x90, 0x91, 0x92, 0x93, 0x94,
          0x95, 0x9a, 0x9b, 0x9d, 0x9f, 0xa0, 0xa7, 0xab, 0xb2, 0xb3, 0xb4,
          0xb7, 0xbb, 0xc6, 0xc7, 0xca, 0xcc, 0xd7, 0xda, 0xdc, 0xdd, 0xe0,
          0xe1, 0xe2, 0xe3, 0xe4}
DATASIZE = {0xd3: 1, 0xd4: 2, 0xd2: 4}


def is_print(b):
    # 0x7c ('|' nel font di Origin e' una 'e' accentata) manca in Nuvie, e la ScummVM di
    # scummvm-it lo stampa: serve alla traduzione italiana e non compare nei dati originali
    return b == 0x0a or 0x20 <= b <= 0x7a or b in (0x7b, 0x7c, 0x7e)


def is_valop(b):
    return b in VALOPS


def is_ctrl(b):
    return (b >= 0xa1 or b in (0x9c, 0x9e)) and b not in VALOPS and b not in DATASIZE


# nomi per il listato (da Nuvie)
OPNAMES = {
    0x81: 'GT', 0x82: 'GE', 0x83: 'LT', 0x84: 'LE', 0x85: 'NE', 0x86: 'EQ',
    0x90: 'ADD', 0x91: 'SUB', 0x92: 'MUL', 0x93: 'DIV', 0x94: 'LOR', 0x95: 'LAND',
    0x9a: 'CANCARRY', 0x9b: 'WEIGHT', 0x9c: 'HORSE', 0x9d: 'HORSED', 0x9e: 'SLEEP',
    0x9f: 'HASOBJ', 0xa0: 'RAND', 0xa1: 'IF', 0xa2: 'ENDIF', 0xa3: 'ELSE',
    0xa4: 'SETF', 0xa5: 'CLEARF', 0xa6: 'DECL', 0xa7: 'EVAL', 0xa8: 'ASSIGN',
    0xab: 'FLAG', 0xb0: 'JUMP', 0xb2: 'VAR', 0xb3: 'SVAR', 0xb4: 'DATA',
    0xb5: 'DPRINT', 0xb6: 'BYE', 0xb7: 'INDEXOF', 0xb8: 'ENDDATA', 0xb9: 'NEW',
    0xba: 'DELETE', 0xbb: 'OBJCOUNT', 0xbe: 'INVENTORY', 0xbf: 'PORTRAIT',
    0xc4: 'ADDKARMA', 0xc5: 'SUBKARMA', 0xc6: 'INPARTY', 0xc7: 'OBJINPARTY',
    0xc9: 'GIVE', 0xca: 'JOIN', 0xcb: 'WAIT', 0xcc: 'LEAVE', 0xcd: 'WORKTYPE',
    0xd6: 'RESURRECT', 0xd7: 'NPCNEARBY', 0xd8: 'SETNAME', 0xd9: 'HEAL',
    0xda: 'WOUNDED', 0xdb: 'CURE', 0xdc: 'POISONED', 0xdd: 'NPC', 0xe0: 'EXP',
    0xe1: 'LVL', 0xe2: 'STR', 0xe3: 'INT', 0xe4: 'DEX', 0xee: 'ENDANSWER',
    0xef: 'KEYWORDS', 0xf1: 'SLOOK', 0xf2: 'SCONVERSE', 0xf3: 'SPREFIX',
    0xf6: 'ANSWER', 0xf7: 'ASK', 0xf8: 'ASKC', 0xf9: 'INPUTSTR', 0xfb: 'INPUT',
    0xfc: 'INPUTNUM', 0xff: 'SIDENT',
}
OPCODES = {v: k for k, v in OPNAMES.items()}

# quanti operandi consuma ciascun operatore nelle espressioni (notazione polacca inversa)
ARITY = {0x81: 2, 0x82: 2, 0x83: 2, 0x84: 2, 0x85: 2, 0x86: 2, 0x90: 2, 0x91: 2,
         0x92: 2, 0x93: 2, 0x94: 2, 0x95: 2, 0x9a: 1, 0x9b: 2, 0x9d: 1, 0x9f: 3,
         0xa0: 2, 0xab: 2, 0xb2: 1, 0xb3: 1, 0xb4: 2, 0xb7: 2, 0xbb: 2, 0xc6: 1,
         0xc7: 2, 0xca: 1, 0xcc: 1, 0xd7: 1, 0xda: 1, 0xdc: 1, 0xdd: 2, 0xe0: 2,
         0xe1: 2, 0xe2: 2, 0xe3: 2, 0xe4: 2}
LOC_OPS = {0xb4, 0xb7}          # DATA e INDEXOF: il primo operando e' una posizione
TEXT_STMTS = {0xef, 0xf8, 0xf1}  # KEYWORDS, ASKC, SLOOK: opcode + testo


class ParseError(Exception):
    pass


# --- token -------------------------------------------------------------------
#
# Text(data)                  testo stampabile
# Junk(byte)                  byte ignorato dall'interprete
# Stmt(op, vals)              istruzione; vals = lista di Val
# Jump(target)                JUMP a indirizzo (target = id token)
# Ident(num, name)            SIDENT
# TextStmt(op, data)          KEYWORDS/ASKC/SLOOK
# Data(items)                 tabella dati fino a ENDDATA incluso
#
# Val(kind, value): kind = 'raw' (byte singolo), 'd3', 'd4', 'd2', 'eval'
#                   loc = id token destinazione se il valore e' una posizione

class Tok:
    __slots__ = ('kind', 'op', 'vals', 'data', 'num', 'target', 'items', 'addr')

    def __init__(self, kind, **kw):
        self.kind = kind
        self.op = self.vals = self.data = self.num = self.target = self.items = None
        self.addr = None
        for k, v in kw.items():
            setattr(self, k, v)


class Val:
    __slots__ = ('kind', 'value', 'loc')

    def __init__(self, kind, value, loc=None):
        self.kind, self.value, self.loc = kind, value, loc

    def size(self):
        return {'raw': 1, 'eval': 1, 'd3': 2, 'd4': 3, 'd2': 5}[self.kind]

    def encode(self, value=None):
        v = self.value if value is None else value
        if self.kind == 'raw':
            return bytes([v])
        if self.kind == 'eval':
            return b'\xa7'
        if self.kind == 'd3':
            return b'\xd3' + bytes([v])
        if self.kind == 'd4':
            return b'\xd4' + struct.pack('<H', v)
        return b'\xd2' + struct.pack('<I', v)


# --- lettura ------------------------------------------------------------------

def _read_text(s, p, stops):
    """Come add_text(): almeno un byte, poi finche' stampabile."""
    q = p + 1
    while q < len(s) and is_print(s[q]) and q not in stops:
        q += 1
    return q


def _read_stmt(s, p, stops=frozenset()):
    """Come collect_input(), forma standard. Restituisce (vals, nuova posizione).

    Si ferma anche alle destinazioni note (stops): una tabella DATA subito dopo
    un'istruzione non viene mai eseguita, e l'istruzione non deve inglobarla.
    """
    vals = []
    first = True
    while True:
        if not first and p < len(s) and is_print(s[p]) and (p + 1 >= len(s) or not is_valop(s[p + 1])):
            break
        if s[p] == 0xa7 and not first:
            vals.append(Val('eval', 0xa7))
            p += 1
        else:
            b = s[p]
            if b in DATASIZE:
                n = DATASIZE[b]
                if p + 1 + n > len(s):
                    raise ParseError('operando troncato a %#x' % p)
                raw = s[p + 1:p + 1 + n]
                v = raw[0] if n == 1 else struct.unpack('<H' if n == 2 else '<I', raw)[0]
                vals.append(Val({1: 'd3', 2: 'd4', 4: 'd2'}[n], v))
                p += 1 + n
            else:
                vals.append(Val('raw', b))
                p += 1
        first = False
        if p >= len(s) or is_ctrl(s[p]) or p in stops:
            break
    return vals, p


def _find_locs(op, vals):
    """Indici (in vals) dei letterali usati come posizione di una tabella DATA."""
    locs = []
    stack = []  # indice del letterale in vals, oppure None per valori calcolati
    for i, v in enumerate(vals[1:], 1):
        if v.kind == 'eval':
            continue
        if v.kind == 'raw' and is_valop(v.value):
            n = ARITY[v.value]
            args = stack[-n:] if n else []
            del stack[len(stack) - n:]
            if v.value in LOC_OPS and len(args) == 2 and args[0] is not None:
                locs.append(args[0])
            stack.append(None)
        else:
            stack.append(i)
    if op == 0xb5 and stack and stack[0] is not None:  # DPRINT loc, indice
        locs.append(stack[0])
    return locs


def _tokenize(s, starts, data_starts):
    """Divide lo script in token. starts: posizioni dove un token deve iniziare."""
    toks = []
    p = 0
    while p < len(s):
        if p in data_starts:
            # una tabella finisce con ENDDATA, alla destinazione successiva o a fine script
            # (le tabelle di interi non hanno terminatore)
            end = s.find(b'\xb8', p)
            end = len(s) if end < 0 else end + 1
            nxt = min((x for x in starts | data_starts if p < x < end), default=end)
            toks.append(Tok('data', addr=p, data=s[p:nxt]))
            p = nxt
            continue
        b = s[p]
        if is_print(b):
            q = _read_text(s, p, starts | data_starts)
            toks.append(Tok('text', addr=p, data=s[p:q]))
            p = q
        elif is_ctrl(b):
            if b == 0xb0:
                if p + 5 > len(s):
                    raise ParseError('JUMP troncato a %#x' % p)
                toks.append(Tok('jump', addr=p, op=b, target=struct.unpack_from('<I', s, p + 1)[0]))
                p += 5
            elif b == 0xff:
                q = _read_text(s, p + 2, starts)
                toks.append(Tok('ident', addr=p, op=b, num=s[p + 1], data=s[p + 2:q]))
                p = q
            elif b in TEXT_STMTS:
                q = _read_text(s, p + 1, starts)
                toks.append(Tok('textstmt', addr=p, op=b, data=s[p + 1:q]))
                p = q
            else:
                vals, q = _read_stmt(s, p, starts | data_starts)
                toks.append(Tok('stmt', addr=p, op=b, vals=vals))
                p = q
        else:
            toks.append(Tok('junk', addr=p, data=bytes([b])))
            p += 1
        for t in (toks[-1],):
            end = p
            inner = [x for x in starts | data_starts if t.addr < x < end]
            if inner and t.kind not in ('text',):
                raise ParseError('destinazione %#x dentro un token %s a %#x' % (inner[0], t.kind, t.addr))
    return toks


class Script:
    def __init__(self, toks):
        self.toks = toks

    @property
    def npc(self):
        t = self.toks[0]
        return (t.num, t.data.decode('latin-1')) if t.kind == 'ident' else (None, None)


def parse(s):
    """Byte -> Script. Salti e posizioni diventano riferimenti a token."""
    starts, data_starts = set(), set()
    for _ in range(10):
        toks = _tokenize(s, starts, data_starts)
        new_starts, new_data = set(), set()
        for t in toks:
            if t.kind == 'jump':
                new_starts.add(t.target)
            elif t.kind == 'stmt':
                for i in _find_locs(t.op, t.vals):
                    new_data.add(t.vals[i].value)
        if new_starts == starts and new_data == data_starts:
            break
        starts, data_starts = new_starts, new_data
    else:
        raise ParseError('etichette non convergono')
    by_addr = {t.addr: k for k, t in enumerate(toks)}
    for t in toks:
        if t.kind == 'jump':
            if t.target == len(s):
                t.target = len(toks)          # salto a fine script
            elif t.target not in by_addr:
                raise ParseError('JUMP verso %#x, non inizio di token' % t.target)
            else:
                t.target = by_addr[t.target]
        elif t.kind == 'stmt':
            for i in _find_locs(t.op, t.vals):
                a = t.vals[i].value
                if a not in by_addr or toks[by_addr[a]].kind != 'data':
                    raise ParseError('posizione DATA %#x non valida' % a)
                t.vals[i].loc = by_addr[a]
    return Script(toks)


# --- scrittura ----------------------------------------------------------------

def _tok_size(t):
    if t.kind in ('text', 'junk', 'data'):
        return len(t.data)
    if t.kind == 'jump':
        return 5
    if t.kind == 'ident':
        return 2 + len(t.data)
    if t.kind == 'textstmt':
        return 1 + len(t.data)
    return sum(v.size() for v in t.vals)


def assemble(script):
    toks = script.toks
    # una posizione che non sta piu' nel suo formato si allarga a d2; si ripete finche' stabile
    while True:
        addr = []
        p = 0
        for t in toks:
            addr.append(p)
            p += _tok_size(t)
        addr.append(p)
        grew = False
        for t in toks:
            if t.kind == 'stmt':
                for v in t.vals:
                    if v.loc is not None:
                        a = addr[v.loc]
                        limit = {'raw': 0x80, 'd3': 0x100, 'd4': 0x10000, 'd2': 1 << 32}[v.kind]
                        if a >= limit:
                            v.kind = 'd2'
                            grew = True
        if not grew:
            break
    out = bytearray()
    for t in toks:
        if t.kind in ('text', 'junk', 'data'):
            out += t.data
        elif t.kind == 'jump':
            out += b'\xb0' + struct.pack('<I', addr[t.target])
        elif t.kind == 'ident':
            out += bytes([0xff, t.num]) + t.data
        elif t.kind == 'textstmt':
            out += bytes([t.op]) + t.data
        else:
            for v in t.vals:
                out += v.encode(addr[v.loc] if v.loc is not None else None)
    return bytes(out)


# --- listato testuale ---------------------------------------------------------
#
# Una riga per token. Le etichette Lnnn marcano i token raggiunti da salti o
# riferimenti DATA. I testi sono tra virgolette con escape \n \" \\ \xNN.

def _esc(b):
    out = []
    for c in b:
        if c == 0x0a:
            out.append('\\n')
        elif c == 0x22:
            out.append('\\"')
        elif c == 0x5c:
            out.append('\\\\')
        elif 0x20 <= c < 0x7f:
            out.append(chr(c))
        else:
            out.append('\\x%02x' % c)
    return '"' + ''.join(out) + '"'


_ESC_RE = re.compile(r'\\(n|"|\\|x[0-9a-fA-F]{2})')


def _unesc(s):
    if not (len(s) >= 2 and s[0] == '"' and s[-1] == '"'):
        raise ParseError('stringa non valida: %s' % s)
    body = s[1:-1]
    out = bytearray()
    i = 0
    while i < len(body):
        c = body[i]
        if c == '\\':
            m = _ESC_RE.match(body, i)
            if not m:
                raise ParseError('escape non valido in %s' % s)
            e = m.group(1)
            out += b'\n' if e == 'n' else b'"' if e == '"' else b'\\' if e == '\\' else bytes([int(e[1:], 16)])
            i = m.end()
        else:
            out += c.encode('latin-1')
            i += 1
    return bytes(out)


def _fmt_val(v, labels):
    if v.kind == 'eval':
        return 'EVAL'
    if v.loc is not None:
        return '%s@%s' % (v.kind, labels[v.loc])
    if v.kind == 'raw':
        if is_valop(v.value):
            return OPNAMES[v.value]
        return '%d' % v.value
    return '%s:%d' % (v.kind, v.value)


def to_listing(script):
    toks = script.toks
    refs = set()
    for t in toks:
        if t.kind == 'jump':
            refs.add(t.target)
        elif t.kind == 'stmt':
            refs.update(v.loc for v in t.vals if v.loc is not None)
    labels = {k: 'L%03d' % n for n, k in enumerate(sorted(refs))}
    lines = []
    for k, t in enumerate(toks):
        if k in labels:
            lines.append('%s:' % labels[k])
        if t.kind == 'text':
            lines.append('    TEXT %s' % _esc(t.data))
        elif t.kind == 'junk':
            lines.append('    JUNK %d' % t.data[0])
        elif t.kind == 'data':
            lines.append('    DATA %s' % _esc(t.data))
        elif t.kind == 'jump':
            lines.append('    JUMP %s' % labels[t.target])
        elif t.kind == 'ident':
            lines.append('    SIDENT %d %s' % (t.num, _esc(t.data)))
        elif t.kind == 'textstmt':
            lines.append('    %s %s' % (OPNAMES[t.op], _esc(t.data)))
        else:
            name = OPNAMES.get(t.op, 'OP%02X' % t.op)
            args = ' '.join(_fmt_val(v, labels) for v in t.vals[1:])
            lines.append('    %s%s' % (name, ' ' + args if args else ''))
    if len(toks) in labels:
        lines.append('%s:' % labels[len(toks)])
    return '\n'.join(lines) + '\n'


_TOKEN_RE = re.compile(r'"(?:[^"\\]|\\.)*"|\S+')


def from_listing(text):
    toks = []
    labels = {}
    pending = []  # (token, attributo, nome etichetta)
    for ln, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if not s or s.startswith(';'):
            continue
        try:
            if s.endswith(':') and ' ' not in s:
                labels[s[:-1]] = len(toks)
                continue
            parts = _TOKEN_RE.findall(s)
            op = parts[0]
            if op == 'TEXT':
                toks.append(Tok('text', data=_unesc(parts[1])))
            elif op == 'JUNK':
                toks.append(Tok('junk', data=bytes([int(parts[1])])))
            elif op == 'DATA':
                toks.append(Tok('data', data=_unesc(parts[1])))
            elif op == 'JUMP':
                t = Tok('jump', op=0xb0)
                pending.append((t, None, parts[1]))
                toks.append(t)
            elif op == 'SIDENT':
                toks.append(Tok('ident', op=0xff, num=int(parts[1]), data=_unesc(parts[2])))
            elif op in ('KEYWORDS', 'SLOOK', 'ASKC'):
                toks.append(Tok('textstmt', op=OPCODES[op], data=_unesc(parts[1])))
            else:
                code = OPCODES[op] if op in OPCODES else int(op[2:], 16)
                vals = [Val('raw', code)]
                for a in parts[1:]:
                    if a == 'EVAL':
                        vals.append(Val('eval', 0xa7))
                    elif '@' in a:
                        kind, lab = a.split('@')
                        v = Val(kind, 0)
                        pending.append((v, 'loc', lab))
                        vals.append(v)
                    elif ':' in a:
                        kind, n = a.split(':')
                        vals.append(Val(kind, int(n)))
                    elif a in OPCODES:
                        vals.append(Val('raw', OPCODES[a]))
                    else:
                        vals.append(Val('raw', int(a)))
                toks.append(Tok('stmt', op=code, vals=vals))
        except (KeyError, ValueError, IndexError, ParseError) as e:
            raise ParseError('riga %d: %s (%s)' % (ln, s, e))
    for obj, attr, lab in pending:
        if lab not in labels:
            raise ParseError('etichetta sconosciuta %s' % lab)
        if attr is None:
            obj.target = labels[lab]
        else:
            obj.loc = labels[lab]
    return Script(toks)


def structure(sc):
    """Forma logica di uno script (tipi, opcode, valori, destinazioni) senza gli indirizzi:
    due script con la stessa struttura si comportano allo stesso modo."""
    out = []
    for t in sc.toks:
        if t.kind == 'jump':
            out.append(('jump', t.target))
        elif t.kind == 'stmt':
            out.append(('stmt', t.op, tuple((v.kind, v.value) if v.loc is None else ('loc', v.loc) for v in t.vals)))
        elif t.kind == 'data':
            out.append(('data', len(t.data)))
        else:
            out.append((t.kind, t.data))
    return out
