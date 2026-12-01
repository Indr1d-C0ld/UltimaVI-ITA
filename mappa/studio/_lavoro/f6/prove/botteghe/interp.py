"""Interprete dei listati di conversazione di Ultima VI (prototipo per la ricerca sulle botteghe).

Riproduce le regole di Nuvie (scummvm-it/engines/ultima/nuvie/core/converse_interpret.cpp):
cornici IF/ELSE/ENDIF e KEYWORDS/ANSWER/ENDANSWER (do_frame, exec), valutazione delle espressioni in
notazione polacca inversa (eval, evop), tabelle DATA lette sui byte assemblati (get_db_integer,
get_db_string, find_db_string). Il mondo e' finto e configurabile (compagnia, oro, oggetti, flag,
karma, lavoro del PNG); gli scambi di oggetti si registrano senza cambiare gli inventari, cosi' gli
stati restano finiti. Si esplorano tutte le risposte possibili (parole chiave, cifre, tasti) con una
visita in ampiezza degli stati, entro un limite di input per percorso.
"""
import re
import sys
from collections import deque

sys.path.insert(0, '/data/claude/ultima6/tools')
import u6conv  # noqa: E402

OP = u6conv.OPCODES
VALOPS = u6conv.VALOPS

GOLD = 88
DEAD_BODY = 339
MOUSE = 0x162  # OBJ_U6_MOUSE (Sherry), 354


def is_print(b):
    return u6conv.is_print(b)


class Listing:
    """Un listato: token, numero di riga di ogni token, byte assemblati e indirizzi."""

    def __init__(self, path):
        self.path = path
        text = open(path, encoding='latin-1').read()
        self.script = u6conv.from_listing(text)
        self.toks = self.script.toks
        # riga di ogni token: from_listing aggiunge un token per riga non vuota, non commento, non etichetta
        self.line = []
        for ln, line in enumerate(text.splitlines(), 1):
            s = line.strip()
            if not s or s.startswith(';'):
                continue
            if s.endswith(':') and ' ' not in s:
                continue
            self.line.append(ln)
        assert len(self.line) == len(self.toks), path
        self.bytes = u6conv.assemble(self.script)
        addr, p = [], 0
        for t in self.toks:
            addr.append(p)
            p += u6conv._tok_size(t)
        addr.append(p)
        self.addr = addr
        self.npc = self.script.npc[0]
        self.name = self.script.npc[1]
        # parole chiave candidate: la prima di ogni lista, e le stringhe delle tabelle
        kws = []
        for t in self.toks:
            if t.kind == 'textstmt' and t.op == OP['KEYWORDS']:
                for k in t.data.decode('latin-1').split(','):
                    if k and k != '*' and k not in kws:
                        kws.append(k)
        self.keywords = kws
        tabs = []
        for k, t in enumerate(self.toks):
            if t.kind == 'data':
                for s in t.data.split(b'\x00'):
                    s = s.rstrip(b'\xb8')
                    if len(s) >= 2 and all(is_print(c) for c in s):
                        w = s.decode('latin-1')
                        if w not in tabs and w not in kws:
                            tabs.append(w)
        uses_indexof = any(t.kind == 'stmt' and any(v.kind == 'raw' and v.value == OP['INDEXOF'] for v in t.vals)
                           for t in self.toks)
        self.table_strings = tabs if uses_indexof else []
        # costanti confrontate con la variabile 32 (lavoro del PNG)
        self.work_consts = set()
        for t in self.toks:
            if t.kind == 'stmt':
                vals = t.vals
                for i in range(len(vals) - 2):
                    if (vals[i].kind == 'raw' and vals[i].value == 32 and vals[i + 1].kind == 'raw'
                            and vals[i + 1].value == OP['VAR'] and vals[i + 2].kind in ('d3', 'd4')):
                        self.work_consts.add(vals[i + 2].value)

    def db_integer(self, loc, i):
        p = loc + 2 * i
        if p + 1 >= len(self.bytes):
            return 0
        return self.bytes[p] | (self.bytes[p + 1] << 8)

    def db_string(self, loc, i):
        b = self.bytes
        p = loc
        e = 0
        while e < i:
            e += 1
            if p >= len(b) or b[p] == 0xb8:
                return None
            while p < len(b) and is_print(b[p]):
                p += 1
            p += 1
        if p >= len(b):
            return None
        out = bytearray([b[p]])
        p += 1
        while p < len(b) and is_print(b[p]):
            out.append(b[p])
            p += 1
        return out.decode('latin-1')

    def find_db_string(self, loc, s):
        b = self.bytes
        p, i = loc, 0
        while p < len(b) and b[p] != 0xb8:
            if is_print(b[p]):
                q = p
                while q < len(b) and is_print(b[q]):
                    q += 1
                item = b[p:q].decode('latin-1')[:4]
                p = q + 1
                if check_keywords(item, s):
                    return i
            else:
                p += 1
            i += 1
        return i


def check_keywords(keystr, instr):
    if keystr == '*':
        return True
    for k in keystr.split(','):
        if k.lower() == instr[:len(k)].lower():
            return True
    return False


class World:
    """Il mondo finto in cui gira una conversazione."""

    def __init__(self, npc, party=(1, 2, 3, 4), gold=5000, items_all=False, npc_stock=(),
                 flags_self=0, flags_other=0, karma=75, worktype=144, questf=1, carry=1000,
                 wounded=True, poisoned=True, gargish=0, sex=0):
        self.npc = npc
        self.party = list(party)
        self.gold = gold if isinstance(gold, dict) else {a: gold for a in self.party}
        self.items_all = items_all
        self.npc_stock = {}
        for o in npc_stock:
            self.npc_stock[o] = self.npc_stock.get(o, 0) + 1
        self.flags_self = flags_self
        self.flags_other = flags_other
        self.karma = karma
        self.worktype = worktype
        self.questf = questf
        self.carry = carry
        self.wounded = wounded
        self.poisoned = poisoned
        self.gargish = gargish
        self.sex = sex

    def count(self, actor, obj):
        if obj == GOLD:
            return self.gold.get(actor, 0)
        if actor == self.npc:
            return self.npc_stock.get(obj, 0)
        if actor in self.party and self.items_all:
            return 50
        return 0

    def label(self):
        p = []
        p.append('party%d' % len(self.party))
        g = set(self.gold.values())
        p.append('oro%s' % ('/'.join(str(x) for x in sorted(g))))
        if self.items_all:
            p.append('oggetti')
        if self.flags_self:
            p.append('flagself%02x' % self.flags_self)
        if self.flags_other:
            p.append('flagaltri%02x' % self.flags_other)
        p.append('karma%d' % self.karma)
        p.append('lavoro%d' % self.worktype)
        if self.carry != 1000:
            p.append('porta%d' % self.carry)
        return ','.join(p)


class Frame:
    __slots__ = ('run', 'break_c', 'start_c')

    def __init__(self, run, break_c, start_c):
        self.run, self.break_c, self.start_c = run, break_c, start_c

    def key(self):
        return (self.run, self.break_c, self.start_c)


class State:
    def __init__(self):
        self.pc = 0
        self.frames = []
        self.answer_mode = 0  # 0 NO, 1 YES, 2 DONE
        self.vars = {}
        self.svars = {}
        self.flags = {}
        self.decl = (0, 0)
        self.ystr = ''
        self.db = {}  # scritture nelle tabelle (set_db_integer)
        self.input = ''
        self.path = ()  # input dati finora
        self.asks = 0   # quante risposte a ASK (parole chiave) nel percorso
        self.ended = False

    def copy(self):
        s = State.__new__(State)
        s.pc = self.pc
        s.frames = [Frame(*f.key()) for f in self.frames]
        s.answer_mode = self.answer_mode
        s.vars = dict(self.vars)
        s.svars = dict(self.svars)
        s.flags = dict(self.flags)
        s.decl = self.decl
        s.ystr = self.ystr
        s.db = dict(self.db)
        s.input = self.input
        s.path = self.path
        s.asks = self.asks
        s.ended = self.ended
        return s

    def key(self):
        # l'input e $Z (svar 0x23) non contano: il prossimo input li riscrive
        return (self.pc, tuple(f.key() for f in self.frames), self.answer_mode,
                tuple(sorted(self.vars.items())), tuple(sorted((k, v) for k, v in self.svars.items() if k != 0x23)),
                tuple(sorted(self.flags.items())), self.decl, self.ystr, tuple(sorted(self.db.items())))


class NeedInput(Exception):
    def __init__(self, kind, allowed=None):
        self.kind = kind
        self.allowed = allowed


class Branch(Exception):
    """RAND con piu' esiti: si rifa' lo statement con ciascun valore."""

    def __init__(self, choices):
        self.choices = choices


class Run:
    """Esegue un percorso fino al prossimo input, registrando gli eventi."""

    def __init__(self, lst, world, st, events, rand_pick=None):
        self.l = lst
        self.w = world
        self.st = st
        self.events = events
        self.rand_pick = rand_pick
        self.rstr = []
        self.steps = 0

    # --- variabili e mondo ---------------------------------------------------
    def get_var(self, n):
        st, w = self.st, self.w
        if n in st.vars:
            return st.vars[n]
        return {0x10: w.sex, 0x14: w.karma, 0x15: w.gargish, 0x17: len(w.party) - 1,
                0x18: len(w.party) - 1, 0x19: 30, 0x1a: w.questf, 0x20: w.worktype}.get(n, 0)

    def get_svar(self, n):
        st = self.st
        if n in st.svars:
            return st.svars[n]
        if n == 0x17:
            return self.l.name or ''
        if n == 0x19:
            return 'Avatar'
        return ''

    def npc_num(self, n):
        return self.w.npc if n == 0xeb else n

    def flag(self, actor, bit):
        if actor in self.st.flags:
            f = self.st.flags[actor]
        else:
            f = self.w.flags_self if actor == self.w.npc else self.w.flags_other
        return (f >> bit) & 1

    def set_flag(self, actor, bit, on):
        f = self.st.flags.get(actor, self.w.flags_self if actor == self.w.npc else self.w.flags_other)
        f = (f | (1 << bit)) if on else (f & ~(1 << bit))
        self.st.flags[actor] = f
        self.events.append(('flag', self.l.line[self.st.pc], actor, bit, on))

    def render(self, s):
        """Il testo come lo stamperebbe il gioco, per le sole variabili (#n, $n, $Y, $N)."""
        def rep(m):
            c, d = m.group(1), m.group(2)
            if c == '#':
                return str(self.get_var(int(d)))
            if d.isdigit():
                return self.get_svar(int(d))
            if d == 'Y':
                return '[%s]' % self.st.ystr
            if d == 'N':
                return self.l.name or ''
            return m.group(0)
        return re.sub(r'([#$])([0-9A-Z])', rep, s)

    def add_rstr(self, s):
        self.rstr.append(s if s is not None else '')
        return len(self.rstr) - 1

    def get_rstr(self, i):
        return self.rstr[i] if 0 <= i < len(self.rstr) else ''

    # --- espressioni -----------------------------------------------------------
    def evop(self, stk):
        a = stk.pop()
        op = a[0]
        out = [0, 'var']

        def pop():
            return stk.pop()[0] if stk else 0

        def popt():
            return stk.pop() if stk else (0, 'var')
        w = self.w
        if op in (0x81, 0x82, 0x83, 0x84):
            v1, v0 = pop(), pop()
            out[0] = int({0x81: v0 > v1, 0x82: v0 >= v1, 0x83: v0 < v1, 0x84: v0 <= v1}[op])
        elif op == 0x85:
            out[0] = int(pop() != pop())
        elif op == 0x86:
            o1, o2 = popt(), popt()
            if o1[1] == 'var':
                out[0] = int(o1[0] == o2[0])
            else:
                out[0] = int(self.get_rstr(o1[0]).lower() == self.get_rstr(o2[0]).lower())
        elif op == 0x90:
            out[0] = pop() + pop()
        elif op == 0x91:
            v1, v0 = pop(), pop()
            out[0] = v0 - v1
        elif op == 0x92:
            out[0] = pop() * pop()
        elif op == 0x93:
            v1, v0 = pop(), pop()
            if v1 == 0:
                raise StopIteration('divisione per zero')
            out[0] = int(v0 / v1) if v0 * v1 < 0 else v0 // v1
        elif op == 0x94:
            v1, v0 = pop(), pop()
            out[0] = int(bool(v0 or v1))
        elif op == 0x95:
            v1, v0 = pop(), pop()
            out[0] = int(bool(v0 and v1))
        elif op == 0x9a:  # CANCARRY
            pop()
            out[0] = w.carry * 10
        elif op == 0x9b:  # WEIGHT (obj, qty): un peso finto e piccolo
            v1, v0 = pop(), pop()
            out[0] = 1 * v1
        elif op == 0x9d:  # HORSED
            pop()
            out[0] = 0
        elif op == 0x9f:  # HASOBJ (npc, obj, qual)
            v2, v1, v0 = pop(), pop(), pop()
            out[0] = int(w.count(self.npc_num(v0), v1) > 0)
        elif op == 0xa0:  # RAND
            v1, v0 = pop(), pop()
            if v0 >= v1:
                out[0] = v0
            elif self.rand_pick is not None:
                out[0] = min(max(self.rand_pick, v0), v1)
            else:
                ch = list(range(v0, v1 + 1)) if v1 - v0 <= 3 else [v0, v1]
                raise Branch(ch)
        elif op == 0xab:  # FLAG (npc, bit)
            v1, v0 = pop(), pop()
            out[0] = self.flag(self.npc_num(v0), v1) if v1 <= 7 else 0
        elif op == 0xb2:  # VAR
            out[0] = self.get_var(pop())
        elif op == 0xb3:  # SVAR
            out[0] = self.add_rstr(self.get_svar(pop()))
            out[1] = 'svar'
        elif op == 0xb4:  # DATA (loc, index)
            v1, v0 = pop(), pop()
            if self.st.decl[1] == 0xb3:
                s = self.l.db_string(v0, v1)
                out[0] = self.add_rstr(s or '')
                out[1] = 'svar'
                self.events.append(('dstr', self.l.line[self.st.pc], s))
            else:
                out[0] = self.st.db.get((v0, v1), self.l.db_integer(v0, v1))
                self.events.append(('dint', self.l.line[self.st.pc], v0, v1, out[0]))
        elif op == 0xb7:  # INDEXOF (loc, svar)
            v1, v0 = pop(), pop()
            out[0] = self.l.find_db_string(v0, self.get_svar(v1))
        elif op == 0xbb:  # OBJCOUNT (npc, obj)
            v1, v0 = pop(), pop()
            out[0] = w.count(self.npc_num(v0), v1)
        elif op == 0xc6:  # INPARTY
            out[0] = int(self.npc_num(pop()) in w.party)
        elif op == 0xc7:  # OBJINPARTY (obj, qual)
            v1, v0 = pop(), pop()
            who = [a for a in w.party if w.count(a, v0) > 0]
            out[0] = who[0] if who else 0x8001
        elif op == 0xca:  # JOIN
            pop()
            out[0] = 2
        elif op == 0xcc:  # LEAVE
            pop()
            out[0] = 2
        elif op == 0xd7:  # NPCNEARBY: nessuno vicino (le scene speciali, come Taynith da Dr Cat, restano fuori)
            pop()
            out[0] = 0
        elif op == 0xda:  # WOUNDED
            pop()
            out[0] = int(w.wounded)
        elif op == 0xdc:  # POISONED
            pop()
            out[0] = int(w.poisoned)
        elif op == 0xdd:  # NPC (indice nella compagnia, ?)
            v1, v0 = pop(), pop()
            out[0] = w.party[v0] if 0 <= v0 < len(w.party) else 0
        elif op in (0xe0, 0xe1, 0xe2, 0xe3, 0xe4):  # EXP LVL STR INT DEX: valore + aggiunta
            v1, v0 = pop(), pop()
            base = {0xe0: 500, 0xe1: 4, 0xe2: 20, 0xe3: 20, 0xe4: 20}[op]
            out[0] = base + v1
            if v1:
                self.events.append(('attr', self.l.line[self.st.pc], op, v0, v1))
        else:
            raise StopIteration('evop sconosciuto %x' % op)
        stk.append(tuple(out))

    def eval_from(self, vals, vi):
        stk = []
        for v, ds in vals[vi:]:
            stk.append((v, 'var'))
            if v in VALOPS and not ds:
                self.evop(stk)
        del vals[vi:]
        if not stk:
            vals.append((0, 0))
        else:
            for v in stk:
                vals.append((v[0], 0))
        # il tipo (svar) si perde come in Nuvie, tranne che per l'ultima EQ: la si rifa' nel valutatore

    def collect(self, t, run):
        vals = []
        arg = 1
        for v in t.vals:
            if v.kind == 'eval':
                if run:
                    self.eval_from(vals, arg)
                    arg += 1
            elif v.loc is not None:
                vals.append((self.l.addr[v.loc], 1))
            else:
                vals.append((v.value, 0 if v.kind == 'raw' else 1))
        return [x[0] for x in vals]

    # --- cornici -----------------------------------------------------------------
    def top(self):
        return self.st.frames[-1] if self.st.frames else None

    def enter(self, c):
        top = self.top()
        self.st.frames.append(Frame(top.run if top else True, 0, c))

    def leave(self):
        if self.st.frames:
            self.st.frames.pop()

    def do_frame(self, c):
        if c == OP['IF']:
            self.enter(c)
        elif c == OP['ENDIF']:
            self.leave()
        elif c == OP['KEYWORDS']:
            top = self.top()
            if not top or top.start_c != OP['KEYWORDS']:
                self.enter(c)
        elif c == OP['ENDANSWER']:
            self.leave()
        top = self.top()
        if c != 0 and top and c == top.break_c:
            top.run = not top.run

    def running(self):
        top = self.top()
        return not top or top.run

    def set_break(self, c):
        if self.top():
            self.top().break_c = c

    def set_run(self, r):
        if self.top():
            self.top().run = r

    # --- esecuzione ----------------------------------------------------------------
    def step_until_input(self, max_steps=20000):
        """Esegue finche' serve un input (NeedInput) o la conversazione finisce."""
        st, toks = self.st, self.l.toks
        while True:
            self.steps += 1
            if self.steps > max_steps:
                st.ended = True
                self.events.append(('troppi_passi', self.l.line[min(st.pc, len(toks) - 1)]))
                return None
            if st.pc >= len(toks):
                st.ended = True
                return None
            t = toks[st.pc]
            self.rstr = []
            if t.kind in ('text', 'junk'):
                self.do_frame(0)
                if t.kind == 'text' and self.running():
                    self.events.append(('text', self.l.line[st.pc], self.render(t.data.decode('latin-1'))))
                st.pc += 1
                continue
            if t.kind == 'data':
                st.ended = True
                return None
            if t.kind == 'jump':
                self.do_frame(OP['JUMP'])
                if self.running():
                    st.pc = t.target
                    st.frames = []
                    continue
                st.pc += 1
                continue
            if t.kind == 'ident':
                st.pc += 1
                continue
            if t.kind == 'textstmt':
                op = t.op
                self.do_frame(op)
                if self.running():
                    if op == OP['KEYWORDS']:
                        if st.answer_mode != 2:
                            st.answer_mode = 0
                            if check_keywords(t.data.decode('latin-1'), st.input):
                                st.answer_mode = 1
                    elif op == OP['ASKC']:
                        st.answer_mode = 0
                        st.pc += 1
                        raise NeedInput('askc', t.data.decode('latin-1'))
                st.pc += 1
                continue
            # statement
            op = t.op
            run_before = None
            # IF/KEYWORDS/ENDIF/ENDANSWER aprono o chiudono la cornice prima di valutare
            self.do_frame(op)
            if not self.running():
                st.pc += 1
                continue
            try:
                vals = self.collect(t, True)
            except Branch:
                raise
            except StopIteration as e:
                self.events.append(('errore', self.l.line[st.pc], str(e)))
                st.ended = True
                return None
            r = self.do_ctrl(op, vals[1:])
            if r == 'jumped':
                continue
            if r == 'bye':
                st.ended = True
                return None
            st.pc += 1
            if r is not None:
                raise r

    def do_ctrl(self, op, a):
        st, w = self.st, self.w
        line = self.l.line[st.pc]

        def arg(i):
            return a[i] if i < len(a) else 0
        name = u6conv.OPNAMES.get(op, 'OP%02X' % op)
        if name == 'IF':
            self.set_break(OP['ELSE'])
            self.set_run(bool(arg(0)))
        elif name in ('ENDIF', 'ELSE', 'ENDANSWER', 'SCONVERSE', 'SPREFIX', 'PORTRAIT', 'WAIT', 'INVENTORY'):
            pass
        elif name == 'SETF':
            self.set_flag(self.npc_num(arg(0)), arg(1), True)
        elif name == 'CLEARF':
            self.set_flag(self.npc_num(arg(0)), arg(1), False)
        elif name == 'DECL':
            v0, v1 = arg(0), arg(1)
            self.db_lvar = None
            rest = a[2:]
            if rest and rest[0] == 0xb2:
                st.decl = ('db', v0, self.get_var(v1))
            elif rest and rest[0] == 0xb4:
                st.decl = ('db', v0, v1)
            else:
                st.decl = (v0, v1)
        elif name == 'ASSIGN':
            v0 = arg(0)
            d = st.decl
            if d and d[0] == 'db':
                st.db[(d[1], d[2])] = v0
                self.events.append(('dbset', line, d[1], d[2], v0))
            elif d[1] == 0xb3:
                st.svars[d[0]] = self.get_rstr(v0)
            elif d[1] == 0xb2:
                st.vars[d[0]] = v0
            st.decl = (0, 0)
        elif name == 'SETNAME':
            n = self.npc_num(arg(0))
            st.ystr = 'm%d' % n
            st.svars[0x22] = st.ystr
            st.decl = (0, 0)
        elif name == 'JUMP':
            pass
        elif name == 'DPRINT':
            s = self.l.db_string(arg(0), arg(1))
            self.events.append(('text', line, s or ''))
        elif name == 'BYE':
            return 'bye'
        elif name == 'NEW':
            self.events.append(('new', line, self.npc_num(arg(0)), arg(1), arg(2), arg(3)))
        elif name == 'DELETE':
            actor = self.npc_num(arg(0))
            have = w.count(actor, arg(1))
            self.events.append(('del', line, actor, arg(1), arg(2), arg(3), have))
        elif name == 'GIVE':
            self.events.append(('give', line, arg(0), arg(1), self.npc_num(arg(2)), self.npc_num(arg(3))))
        elif name == 'ADDKARMA':
            self.events.append(('karma', line, arg(0)))
        elif name == 'SUBKARMA':
            self.events.append(('karma', line, -arg(0)))
        elif name in ('HEAL', 'CURE', 'RESURRECT', 'HORSE'):
            self.events.append((name.lower(), line, self.npc_num(arg(0))))
        elif name == 'SLEEP':
            self.events.append(('sleep', line))
        elif name == 'WORKTYPE':
            self.events.append(('worktype', line, self.npc_num(arg(0)), arg(1)))
        elif name == 'KEYWORDS':
            pass
        elif name == 'ANSWER':
            self.set_break(OP['KEYWORDS'])
            if st.answer_mode == 1:
                self.set_run(True)
                st.answer_mode = 2
            else:
                self.set_run(False)
        elif name == 'ASK':
            st.answer_mode = 0
            return NeedInput('ask')
        elif name in ('INPUTSTR', 'INPUT'):
            if name == 'INPUTSTR':
                st.answer_mode = 0
            st.decl = (arg(0), arg(1))
            return NeedInput('inputstr' if name == 'INPUTSTR' else 'input')
        elif name == 'INPUTNUM':
            st.decl = (arg(0), arg(1))
            return NeedInput('inputnum')
        else:
            self.events.append(('ignoto', line, name))
        return None


def give_input(st, kind, value):
    st.input = value
    if kind in ('input', 'inputstr', 'inputnum'):
        d = st.decl
        if d and d[0] != 'db':
            if d[1] == 0xb2:
                try:
                    st.vars[d[0]] = int(value)
                except ValueError:
                    st.vars[d[0]] = 0
            elif d[1] == 0xb3:
                st.svars[d[0]] = value
    st.svars[0x23] = value
    st.path = st.path + (value,)
    if kind == 'ask':
        st.asks += 1


NUMS_MENU = [str(i) for i in range(0, 11)]
NUMS_FREE = ['0', '1', '2', '3', '5', '10', '20', '50', '100', '200', '500']


def candidates(lst, kind, allowed):
    if kind == 'askc':
        return list(allowed)
    if kind == 'inputnum':
        return NUMS_MENU
    if kind == 'input':
        return NUMS_FREE
    if kind == 'inputstr':
        return NUMS_FREE + lst.keywords[:40]
    # ask: parole chiave del listato e voci delle tabelle ('bye' compresa: Elad fa la sua domanda al congedo)
    return list(lst.keywords) + lst.table_strings


def explore(lst, world, max_inputs=6, max_states=40000, max_steps_total=4000000, max_ask=2, prune_after_gold=True):
    """Visita in ampiezza: restituisce i segmenti (percorso di input, eventi fino al prossimo input)."""
    segments = []
    seen = set()
    start = State()
    q = deque([(start, None, None)])
    total_steps = 0
    nstates = 0
    truncated = False
    while q:
        st, kind, value = q.popleft()
        st = st.copy()
        if kind is not None:
            give_input(st, kind, value)
        pending = [(st, None)]
        while pending:
            s, rpick = pending.pop()
            events = []
            r = Run(lst, world, s, events, rand_pick=rpick)
            need = None
            snap = s.copy()
            try:
                r.step_until_input()
            except NeedInput as ni:
                need = ni
            except Branch as b:
                for c in b.choices:
                    pending.append((snap.copy(), c))
                continue
            total_steps += r.steps
            segments.append((s.path, events))
            if need is None or s.ended:
                continue
            # dopo un pagamento non si va avanti: gli acquisti seguenti si raggiungono anche dall'inizio
            if prune_after_gold and s.asks >= 1 and any((e[0] in ('del', 'new') and e[3] == GOLD) or (e[0] == 'give' and e[2] == GOLD)
                                        for e in events):
                continue
            if len(s.path) >= max_inputs:
                truncated = True
                continue
            k = s.key()
            if k in seen:
                continue
            seen.add(k)
            nstates += 1
            if nstates > max_states or total_steps > max_steps_total:
                truncated = True
                q.clear()
                break
            if need.kind == 'ask' and s.asks >= max_ask:
                truncated = True
                continue
            for c in candidates(lst, need.kind, need.allowed):
                q.append((s, need.kind, c))
    return segments, {'stati': nstates, 'passi': total_steps, 'troncato': truncated}
