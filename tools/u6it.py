#!/usr/bin/env python3
"""Ultima VI in italiano: estrazione dei testi e ricostruzione dei file del gioco.

  u6it.py extract   originale -> src/ (listati degli script, font) e traduzione/*.po
  u6it.py build     originale + mod/ + traduzione/ -> build/ul6
  u6it.py check     verifica i cataloghi senza scrivere nulla

La cartella originale non viene mai modificata. Un catalogo .po con tutte le
msgstr vuote produce file identici all'originale (collaudo di F0).
"""
import argparse
import os
import re
import shutil
import struct
import sys

import u6conv
import u6lib
import u6lzw
import u6po

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG = os.path.join(ROOT, 'ul6')
SRC = os.path.join(ROOT, 'src')
TRAD = os.path.join(ROOT, 'traduzione')
MOD = os.path.join(ROOT, 'mod')
BUILD = os.path.join(ROOT, 'build', 'ul6')

class BuildError(Exception):
    pass


def rd(name, base=ORIG):
    with open(os.path.join(base, name), 'rb') as f:
        return f.read()


# --- set di caratteri ------------------------------------------------------------
#
# traduzione/charset.tsv: una riga per carattere non ASCII, "à<TAB>0x5b".
# Il byte scelto deve avere il glifo corrispondente nel font (mod/U6.CH.png).

def load_charset():
    table = {}
    path = os.path.join(TRAD, 'charset.tsv')
    if os.path.exists(path):
        for line in open(path, encoding='utf-8'):
            line = line.split('#', 1)[0].rstrip('\n')
            if line.strip():
                ch, code = line.split('\t')
                table[ch] = int(code, 0)
    return table


def check_slots(text, charset, where, runes=False):
    """Un carattere ASCII il cui glifo ora e' una lettera accentata comparirebbe
    come tale: e' ammesso solo dentro le rune dei libri (< >)."""
    slots = {chr(b) for b in charset.values() if b < 0x80}
    inside = False
    for ch in text:
        if runes and ch in '<>':
            inside = ch == '<'
        elif ch in slots and not inside:
            raise BuildError('%s: %r ora e\' una lettera accentata nel font: %r' % (where, ch, text))


def encode(text, charset, where, runes=False):
    check_slots(text, charset, where, runes)
    out = bytearray()
    for ch in text:
        if ch in charset:
            out.append(charset[ch])
        elif ord(ch) < 0x80:
            out.append(ord(ch))
        else:
            raise BuildError('%s: carattere %r senza posto nel font (aggiungilo a charset.tsv)' % (where, ch))
    return bytes(out)


def dec(b):
    return b.decode('latin-1')


# --- dialoghi ---------------------------------------------------------------------

def converse_items():
    for letter in 'AB':
        items = u6lib.read(rd('CONVERSE.' + letter), 4)
        for k, raw in enumerate(items):
            yield letter, k, raw


def script_id(letter, k, sc):
    num, name = sc.npc
    return '%s%03d_%s' % (letter, k, re.sub(r'\W', '_', name or 'anon'))


STR_TABLE = re.compile(rb'(?:[\x20-\x7a\x7b\x7e\n]+\x00)+\xb8?')


# voci di almeno 2 caratteri: una voce di 1 carattere e' quasi sempre un intero
# (tabella di prezzi) che per caso e' stampabile
TABLE_ITEM = re.compile(rb'(?<![^\x00])[^\x00\xb8]{2,}(?=\x00)')


def is_string_table(data):
    return STR_TABLE.fullmatch(data) is not None


def converse_units(sid, sc):
    """(ctxt, testo, commento) per ogni unita' traducibile di uno script."""
    last_kw = None
    for t in sc.toks:
        if t.kind == 'ident':
            yield sid + '|nome', t.data, 'Nome dell\'NPC (compare in "Tu vedi..." e nei ritratti)'
        elif t.kind == 'textstmt' and t.op == 0xf1:
            yield sid + '|aspetto', t.data, 'Descrizione dell\'aspetto'
        elif t.kind == 'textstmt' and t.op == 0xef:
            last_kw = dec(t.data)
            yield sid + '|parole', t.data, 'Parole chiave: separate da virgole, contano solo le prime 4 lettere'
        elif t.kind == 'textstmt' and t.op == 0xf8:
            yield sid + '|tasti', t.data, 'Tasti accettati come risposta (es. "yn" = si/no)'
        elif t.kind == 'text':
            yield sid, t.data, ('risposta a: ' + last_kw) if last_kw else None
        elif t.kind == 'data' and is_string_table(t.data):
            for m in TABLE_ITEM.finditer(t.data):
                yield sid + '|tabella', m.group(), 'Voce di tabella (le prime 4 lettere servono anche da parola chiave)'


def apply_converse(sid, sc, tr, charset, used):
    def get(ctxt, data):
        e = tr.get((ctxt, dec(data)))
        if e is None or not e.msgstr:
            return data
        used.add((ctxt, e.msgid))
        b = encode(e.msgstr, charset, '%s %r' % (ctxt, e.msgid[:40]))
        bad = [c for c in b if not u6conv.is_print(c)]
        if bad:
            raise BuildError('%s: byte %s non stampabile nel dialogo: %r' % (ctxt, hex(bad[0]), e.msgstr))
        return b

    for t in sc.toks:
        if t.kind == 'ident':
            t.data = get(sid + '|nome', t.data)
        elif t.kind == 'textstmt':
            key = {0xf1: '|aspetto', 0xef: '|parole', 0xf8: '|tasti'}[t.op]
            t.data = get(sid + key, t.data)
        elif t.kind == 'text':
            t.data = get(sid, t.data)
        elif t.kind == 'data' and is_string_table(t.data):
            t.data = TABLE_ITEM.sub(lambda m: get(sid + '|tabella', m.group()), t.data)


# --- nomi degli oggetti (LOOK.LZD) ---------------------------------------------------

def parse_look(p):
    ents, i = [], 0
    while i + 2 <= len(p):
        tile = struct.unpack_from('<H', p, i)[0]
        j = p.find(b'\0', i + 2)
        if j < 0:  # l'ultima voce del file originale non ha terminatore
            ents.append((tile, p[i + 2:], False))
            break
        ents.append((tile, p[i + 2:j], True))
        i = j + 1
    return ents


def build_look(ents):
    return b''.join(struct.pack('<H', t) + s + (b'\0' if z else b'') for t, s, z in ents)


# Articoli: 2 bit per tile in TILEFLAG (da 0x1400) scelgono l'articolo del nome. In italiano
# i valori 2 e 3 sono "un " e "una " (la ScummVM di scummvm-it li stampa cosi'); uno, un', il,
# la, l', partitivi... restano scritti nel nome.
TILEFLAG_ARTICLE = 0x1400
ARTICLES_IT = (('una ', 3), ('un ', 2))


# --- libri, cartelli, lapidi (BOOK.DAT) ---------------------------------------------

def book_items():
    return u6lib.read(rd('BOOK.DAT'), 2)


# --- testi delle scene: introduzione, zingara, finale -----------------------------------------------------

EXE_STR = re.compile(rb'(?<=\x00)[\x20-\x7e\n]{2,}(?=\x00)')
NOT_TEXT = re.compile(rb'^[\w.\\:]+\.\w{1,3}$|Turbo-C|Borland|\.asm$|^[A-Z0-9_]+$|^%[-\d.lx]*[sdcxu]$')


# stringhe di testo che non seguono un NUL (per esempio subito dopo una tabella di puntatori)
EXTRA_STRINGS = {'END.EXE': [0x8942]}   # "A glowing portal springs from the floor!", prima riga del finale


def exe_strings(name):
    d = rd(name)
    trovate = []
    for m in EXE_STR.finditer(d):
        s = m.group()
        if re.search(rb'[a-z]{2}', s) and not NOT_TEXT.search(s):
            trovate.append((m.start(), s))
    for off in EXTRA_STRINGS.get(name, []):
        trovate.append((off, d[off:d.index(b'\x00', off)]))
    yield from sorted(trovate)


# I testi inglesi delle scene stanno in U.EXE (introduzione, zingara) ed END.EXE (finale)
# dell'originale, a frammenti consecutivi: si traduce un passaggio intero (narrazione.po) e la
# ScummVM di scummvm-it lo ritrova, intero o a frammenti, nella tabella u6it_cut.tab.
NARRATIVE = ('U.EXE', 'END.EXE')


def narrative_groups(name):
    """Liste di (offset, testo) consecutive: un frammento che finisce con uno spazio
    continua nel successivo."""
    groups, cur = [], []
    items = list(exe_strings(name))
    data = rd(name)
    for i, (off, s) in enumerate(items):
        cur.append((off, s))
        nxt_off, nxt = items[i + 1] if i + 1 < len(items) else (0, b'')
        gap = data[off + len(s):nxt_off]
        adjacent = 0 < len(gap) <= 4 and not gap.strip(b'\0')
        if not (adjacent and (s.endswith(b' ') or nxt.startswith(b' '))):
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    return groups


def group_ctxt(name, group):
    return '%s 0x%05x+%d' % (name, group[0][0], len(group))


# Codici % delle scene: quelli di printf (%c, %s, %2d...), i codici di impaginazione (%P, %F)
# e ogni altro % seguito da un carattere: la traduzione deve avere gli stessi dell'originale,
# nello stesso ordine.
NARR_PH = re.compile(rb'%[-\d.l]*[a-zA-Z%]|%.?', re.S)


# --- font (U6.CH) ------------------------------------------------------------------

def font_to_png(data, path):
    from PIL import Image
    img = Image.new('1', (128, 16 * 8 * (len(data) // 2048)))
    for c in range(len(data) // 8):
        for y in range(8):
            row = data[c * 8 + y]
            for x in range(8):
                if row & (0x80 >> x):
                    img.putpixel((c % 16 * 8 + x, c // 16 * 8 + y), 1)
    img.save(path)


def png_to_font(path, size):
    from PIL import Image
    img = Image.open(path).convert('L')
    out = bytearray(size)
    for c in range(size // 8):
        for y in range(8):
            row = 0
            for x in range(8):
                if img.getpixel((c % 16 * 8 + x, c // 16 * 8 + y)) >= 128:
                    row |= 0x80 >> x
            out[c * 8 + y] = row
    return bytes(out)


# --- font proporzionale dell'introduzione e del finale (U6.SET) --------------------
#
# LZW; dopo la decompressione: [0] altezza, [2] valore del pixel acceso, larghezze da
# 0x4, offset dei glifi (byte basso da 0x104, alto da 0x204), un byte per pixel.
# Le lettere accentate si ricavano dalla vocale di base con l'accento nelle righe 0-1.

# U6.SET ha 256 glifi e da 0x80 in su sono liberi: le accentate della narrazione
# stanno li', cosi' i glifi ASCII restano intatti
NARR_CHARSET = {'à': 0x80, 'è': 0x81, 'é': 0x82, 'ì': 0x83, 'ò': 0x84, 'ù': 0x85}

ACCENT_BASE = {'à': ('a', 'grave'), 'è': ('e', 'grave'), 'é': ('e', 'acuto'),
               'ì': ('i', 'grave'), 'ò': ('o', 'grave'), 'ù': ('u', 'grave')}


def wou_font_with_accents(data, charset):
    d = bytearray(data)
    h, on = d[0], d[2]
    for ch, code in charset.items():
        if ch not in ACCENT_BASE:
            continue
        base, kind = ACCENT_BASE[ch]
        b = ord(base)
        w = d[4 + b]
        off = d[0x204 + b] * 256 + d[0x104 + b]
        px = bytearray(d[off:off + w * h])
        if base == 'i':
            px[0:2 * w] = bytes(2 * w)          # via il puntino
        mid = w // 2
        cols = (mid - 1, mid) if kind == 'grave' else (mid + 1, mid)
        for row, col in zip((0, 1), cols):
            px[row * w + col] = on
        new_off = len(d)
        d += px
        d[4 + code] = w
        d[0x104 + code] = new_off & 0xff
        d[0x204 + code] = new_off >> 8
    return bytes(d)


# --- extract -------------------------------------------------------------------------

MANUAL_NOTES = ('F3', 'u6-fix', 'nota')


def po_merge(path, entries, header):
    """Scrive il catalogo conservando le traduzioni gia' presenti."""
    old = u6po.read(path) if os.path.exists(path) else {}
    for e in entries:
        o = old.get((e.ctxt, e.msgid))
        if o:
            e.msgstr, e.flags = o.msgstr, o.flags
            # i commenti aggiunti a mano (note di traduzione, correzioni) restano
            e.comments += [c for c in o.comments if c not in e.comments and c.startswith(MANUAL_NOTES)]
    u6po.write(path, entries, header)


def dedup(entries):
    seen, out = set(), []
    for e in entries:
        if (e.ctxt, e.msgid) not in seen:
            seen.add((e.ctxt, e.msgid))
            out.append(e)
    return out


def cmd_extract(args):
    os.makedirs(os.path.join(SRC, 'converse'), exist_ok=True)
    os.makedirs(TRAD, exist_ok=True)

    conv = []
    for letter, k, raw in converse_items():
        if raw is None:
            continue
        s, _ = u6lib.unpack_converse(raw)
        sc = u6conv.parse(s)
        sid = script_id(letter, k, sc)
        with open(os.path.join(SRC, 'converse', sid + '.u6s'), 'w', encoding='latin-1') as f:
            f.write('; %s - CONVERSE.%s elemento %d, NPC %d\n' % (sc.npc[1], letter, k, sc.npc[0]))
            f.write(u6conv.to_listing(sc))
        # i testi da tradurre vengono dal listato modificato, se c'e' (mod/converse)
        modpath = os.path.join(MOD, 'converse', sid + '.u6s')
        if os.path.exists(modpath):
            sc = u6conv.from_listing(open(modpath, encoding='latin-1').read())
        for ctxt, text, com in converse_units(sid, sc):
            conv.append(u6po.Entry(ctxt, dec(text), comments=[com] if com else []))
    po_merge(os.path.join(TRAD, 'dialoghi.po'), dedup(conv), 'CONVERSE.A CONVERSE.B')

    look = [u6po.Entry('oggetto', dec(s), comments=['tile %d; \\x = solo plurale, /x = solo singolare' % t])
            for t, s, _ in parse_look(u6lzw.decompress(rd('LOOK.LZD'))) if s]
    po_merge(os.path.join(TRAD, 'oggetti.po'), dedup(look), 'LOOK.LZD')

    books = []
    for k, it in enumerate(book_items()):
        if it and it.rstrip(b'\0'):
            books.append(u6po.Entry('libro %03d' % k, dec(it.rstrip(b'\0')),
                                    comments=['testo tra < > = scritto in rune o in gargoyle']))
    po_merge(os.path.join(TRAD, 'libri.po'), books, 'BOOK.DAT')

    narr = []
    for name in NARRATIVE:
        for g in narrative_groups(name):
            text = b''.join(s for _, s in g)
            narr.append(u6po.Entry(group_ctxt(name, g), dec(text),
                                   comments=['scena: passaggio intero, in %d frammenti' % len(g)]))
    po_merge(os.path.join(TRAD, 'narrazione.po'), narr, ' '.join(NARRATIVE))

    font_to_png(rd('U6.CH'), os.path.join(SRC, 'U6.CH.png'))
    for f in ('dialoghi', 'oggetti', 'libri', 'narrazione'):
        n = len(u6po.read(os.path.join(TRAD, f + '.po')))
        print('%-11s %5d voci' % (f, n))
    print('listati in', os.path.join(SRC, 'converse'))


# --- build --------------------------------------------------------------------------

def load_po(name):
    path = os.path.join(TRAD, name)
    return u6po.read(path) if os.path.exists(path) else {}


def build_all(charset):
    """Restituisce {nome file: byte} per i file ricostruiti e l'elenco degli avvisi."""
    out, warn = {}, []

    # dialoghi: listato modificato in mod/converse/ se presente, altrimenti l'originale
    tr = load_po('dialoghi.po')
    used = set()
    for letter in 'AB':
        items = u6lib.read(rd('CONVERSE.' + letter), 4)
        new = []
        for k, raw in enumerate(items):
            if raw is None:
                new.append(None)
                continue
            s, compressed = u6lib.unpack_converse(raw)
            sc = u6conv.parse(s)
            sid = script_id(letter, k, sc)
            modpath = os.path.join(MOD, 'converse', sid + '.u6s')
            if os.path.exists(modpath):
                sc = u6conv.from_listing(open(modpath, encoding='latin-1').read())
                # l'interprete deve rileggere i byte con la struttura del listato (un letterale
                # stampabile, per esempio, verrebbe preso per testo)
                if u6conv.structure(u6conv.parse(u6conv.assemble(sc))) != u6conv.structure(sc):
                    raise BuildError('%s: il listato modificato non si rilegge uguale (usa d3:N per i numeri)' % modpath)
            apply_converse(sid, sc, tr, charset, used)
            b = u6conv.assemble(sc)
            new.append(raw if b == s else u6lib.pack_converse(b, compressed))
        out['CONVERSE.' + letter] = u6lib.write(new, 4)
    stale = [k for k, e in tr.items() if e.msgstr and k not in used]
    if stale:
        warn.append('dialoghi.po: %d traduzioni senza corrispondenza (es. %s)' % (len(stale), stale[0]))

    # oggetti: il nome tradotto comincia con l'articolo naturale; "un " e "una "
    # diventano il campo articolo del tile (TILEFLAG), ogni altro articolo resta nel nome
    tr = load_po('oggetti.po')
    ents = parse_look(u6lzw.decompress(rd('LOOK.LZD')))
    tileflag = bytearray(rd('TILEFLAG'))
    new = []
    prev = -1
    for t, s, z in ents:
        e = tr.get(('oggetto', dec(s)))
        if e and e.msgstr:
            name, art = e.msgstr, 0
            for prefix, code in ARTICLES_IT:
                if name.startswith(prefix):
                    name, art = name[len(prefix):], code
                    break
            s = encode(name, charset, 'oggetto %r' % e.msgid)
            for tile in range(prev + 1, min(t, 2047) + 1):
                tileflag[TILEFLAG_ARTICLE + tile] = (tileflag[TILEFLAG_ARTICLE + tile] & 0x3f) | (art << 6)
        prev = t
        new.append((t, s, z))
    look = build_look(new)
    out['LOOK.LZD'] = rd('LOOK.LZD') if look == u6lzw.decompress(rd('LOOK.LZD')) else u6lzw.compress(look)
    out['TILEFLAG'] = bytes(tileflag)

    # libri
    tr = load_po('libri.po')
    items = book_items()
    new = []
    for k, it in enumerate(items):
        e = tr.get(('libro %03d' % k, dec(it.rstrip(b'\0')))) if it else None
        if e and e.msgstr:
            it = encode(e.msgstr, charset, 'libro %03d' % k, runes=True) + b'\0'
        new.append(it)
    out['BOOK.DAT'] = u6lib.write(new, 2)

    # grafica: menu principale in italiano (lettere gotiche ricomposte, tools/glifi_menu.py)
    if charset:
        import glifi_menu
        cwd = os.getcwd()
        os.chdir(os.path.join(ROOT, 'tools'))
        try:
            out['MAINMENU.SHP'] = glifi_menu.mainmenu_shp()
            import pulsanti
            out['VELLUM1.SHP'] = pulsanti.vellum_shp()
        finally:
            os.chdir(cwd)

    # font proporzionale di introduzione e finale: stesse lettere accentate
    if charset:
        out['U6.SET'] = u6lzw.compress(wou_font_with_accents(u6lzw.decompress(rd('U6.SET')), NARR_CHARSET))

    # font
    png = os.path.join(MOD, 'U6.CH.png')
    if os.path.exists(png):
        out['U6.CH'] = png_to_font(png, len(rd('U6.CH')))

    return out, warn


# --- tabelle per la ScummVM di scummvm-it/ (misc/translation.cpp) --------------------

def tab_escape(b):
    out = []
    for c in b:
        if c == 0x5c:
            out.append('\\\\')
        elif c == 0x0a:
            out.append('\\n')
        elif c == 0x09:
            out.append('\\t')
        elif 0x20 <= c < 0x7f:
            out.append(chr(c))
        else:
            out.append('\\x%02x' % c)
    return ''.join(out)


# segnaposto di printf e di string.format di Lua (%.1f del peso)
SVM_FMT = re.compile(r'%[-\d.l]*[sdcxuf%]')


def scummvm_entries():
    entries = dict(load_po('scummvm.po'))
    entries.update(load_po('scummvm_extra.po'))
    return entries


def scummvm_key(ctxt, msgid):
    """Chiave nella tabella: "motore/libro" o "gui/x" diventano "libro\x04msgid" (msgctxt di gettext,
    translate_ctxt() in misc/translation.cpp)."""
    sub = ctxt.partition('/')[2]
    return ((sub + '\x04') if sub else '') + msgid


def encode_gui(text, where):
    """Menu e finestre di dialogo (GUI_DefaultFont): ISO-8859-1, tutte le lettere accentate."""
    for ch in text:
        if not (ch == '\n' or 0x20 <= ord(ch) < 0x7f or 0xa0 <= ord(ch) <= 0xff):
            raise BuildError('%s: carattere %r assente dal font dei menu' % (where, ch))
    return text.encode('latin-1')


def scummvm_gui_table():
    """Tabella dei menu (msgctxt "gui" e "gui/...") come testo."""
    gui = {}
    for (ctxt, msgid), e in scummvm_entries().items():
        if ctxt.partition('/')[0] != 'gui' or not e.msgstr:
            continue
        if SVM_FMT.findall(e.msgstr) != SVM_FMT.findall(e.msgid):
            raise BuildError('scummvm.po %r: segnaposto %% diversi' % msgid)
        gui[scummvm_key(ctxt, msgid).encode('latin-1')] = encode_gui(e.msgstr, 'scummvm.po %r' % msgid[:40])
    return gui


def scummvm_tables(charset):
    """(tabella dei messaggi, tabella delle scene) come testo."""
    msg, scene = {}, {}
    for (ctxt, msgid), e in scummvm_entries().items():
        if ctxt == 'scena':
            if e.msgstr:
                scene[msgid.encode('latin-1')] = encode(e.msgstr, NARR_CHARSET, 'scena %r' % msgid[:40])
            continue
        if ctxt.partition('/')[0] != 'motore':
            continue
        if e.msgstr:
            if SVM_FMT.findall(e.msgstr) != SVM_FMT.findall(e.msgid):
                raise BuildError('scummvm.po %r: segnaposto %% diversi' % msgid)
            msg[scummvm_key(ctxt, msgid).encode('latin-1')] = encode(e.msgstr, charset, 'scummvm.po %r' % msgid[:40])

    # scene: dalle traduzioni di narrazione.po. In ScummVM la stessa frase arriva intera,
    # o a frammenti (image_print successive), con \x7f al posto di %c e senza i codici di
    # impaginazione %P/%F.
    cut = {}
    tr = load_po('narrazione.po')
    for name in NARRATIVE:
        for g in narrative_groups(name):
            e = tr.get((group_ctxt(name, g), dec(b''.join(t for _, t in g))))
            if not (e and e.msgstr):
                continue
            ctxt = group_ctxt(name, g)
            it = encode(e.msgstr, NARR_CHARSET, ctxt)
            full = b''.join(t for _, t in g)
            if NARR_PH.findall(it) != NARR_PH.findall(full):
                raise BuildError('%s: segnaposto %r, l\'originale ha %r (stessi, nello stesso ordine)'
                                 % (ctxt, [x.decode('latin-1') for x in NARR_PH.findall(it)],
                                    [x.decode('latin-1') for x in NARR_PH.findall(full)]))

            def variants(b):
                yield b
                yield b.replace(b'%c', b'\x7f')
                clean = re.sub(rb'%[PF]', b'', b.replace(b'%c', b'\x7f'))
                yield clean
                yield clean.strip(b'\n')
            for k, v in zip(variants(full), variants(it)):
                cut.setdefault(k, v)
            for i, (_, t) in enumerate(g):
                for k, v in zip(variants(t), variants(it if i == 0 else b'')):
                    cut.setdefault(k, v)
    cut.update(scene)
    return msg, cut


def dump_table(table):
    head = '# generato da tools/u6it.py: inglese<TAB>traduzione gia\' codificata per il font\n'
    return head + ''.join('%s\t%s\n' % (tab_escape(k), tab_escape(v)) for k, v in sorted(table.items()) if k)


# i programmi dell'originale: a ScummVM non servono, e nella build non entrano
SOLO_ORIGINALE = ('*.EXE', '*.COM', '*.BAT', '*.PIF')


def cmd_build(args):
    charset = load_charset()
    files, warn = build_all(charset)
    dest = args.out
    if os.path.exists(dest):
        shutil.rmtree(dest)
    shutil.copytree(ORIG, dest, ignore=shutil.ignore_patterns(*SOLO_ORIGINALE))
    changed = []
    for name, data in files.items():
        if data != rd(name):
            changed.append(name)
        with open(os.path.join(dest, name), 'wb') as f:
            f.write(data)
    # marcatore con cui la ScummVM di scummvm-it/ riconosce la variante italiana,
    # e le tabelle dei testi del motore
    shutil.copy(os.path.join(ROOT, 'tools', 'u6it.txt'), os.path.join(dest, 'U6IT.TXT'))
    msg, cut = scummvm_tables(charset)
    gui = scummvm_gui_table()
    for name, table in (('u6it_msg.tab', msg), ('u6it_cut.tab', cut), ('u6it_gui.tab', gui)):
        with open(os.path.join(dest, name), 'w', encoding='latin-1') as f:
            f.write(dump_table(table))
    for w in warn:
        print('AVVISO:', w)
    print('build in %s; file diversi dall\'originale: %s' % (dest, ', '.join(changed) or 'nessuno'))


def cmd_check(args):
    charset = load_charset()
    files, warn = build_all(charset)
    msg, cut = scummvm_tables(charset)
    gui = scummvm_gui_table()
    print('tabelle di ScummVM: %d messaggi, %d testi delle scene, %d voci dei menu' % (len(msg), len(cut), len(gui)))
    for w in warn:
        print('AVVISO:', w)
    diff = [n for n, d in files.items() if d != rd(n)]
    print('ok; file che cambierebbero: %s' % (', '.join(diff) or 'nessuno'))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('extract')
    b = sub.add_parser('build')
    b.add_argument('--out', default=BUILD)
    sub.add_parser('check')
    args = ap.parse_args()
    try:
        {'extract': cmd_extract, 'build': cmd_build, 'check': cmd_check}[args.cmd](args)
    except (BuildError, u6conv.ParseError, ValueError) as e:
        sys.exit('ERRORE: %s' % e)


if __name__ == '__main__':
    main()
