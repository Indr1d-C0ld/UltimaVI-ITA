#!/usr/bin/env python3
"""«Trasferisci un eroe»: le regole con cui un eroe di Ultima IV o di Ultima V entra in Ultima VI.

Compila da solo scummvm-it/engines/ultima/nuvie/save/hero_transfer_rules.h (non vuole il resto di ScummVM) e gli fa
leggere salvataggi finti scritti qui, byte per byte come quelli veri: PARTY.SAV, SAVED.GAM, i salvataggi di Ultima
IV fatti con ScummVM. I risultati si confrontano con le regole dell'originale (U.EXE, segmento 1263), riscritte qui
sotto. Controlla anche che ogni frase delle schermate (u6/intro.lua) abbia la sua traduzione. Senza i sorgenti di
scummvm-it/ (per esempio nella CI) i due file si leggono da tools/scummvm-it.patch.

  python3 tools/test_trasferimento.py                 le prove
  python3 tools/test_trasferimento.py --scrivi DIR    scrive in DIR i salvataggi finti, per provarli a schermo
"""
import os
import random
import re
import shutil
import struct
import subprocess
import sys
import tempfile

import u6it
import u6po

PATCH = os.path.join(u6it.ROOT, 'tools', 'scummvm-it.patch')
RULES = 'engines/ultima/nuvie/save/hero_transfer_rules.h'
INTRO = 'devtools/create_ultima/files/ultima6/scripts/u6/intro.lua'
MALE, FEMALE = 0x0b, 0x0c
AVATAR = 8

HARNESS = r'''
#include <cstdio>
#include "hero_transfer_rules.h"
using namespace Ultima::Nuvie;
// ogni salvataggio: quattro byte di lunghezza, poi i suoi byte; una riga per salvataggio
int main() {
	static unsigned char data[65536];
	unsigned char n[4];
	while (fread(n, 1, 4, stdin) == 4) {
		unsigned int size = n[0] | n[1] << 8 | n[2] << 16 | (unsigned int)n[3] << 24;
		if (size > sizeof(data) || fread(data, 1, size, stdin) != size)
			return 2;
		TransferHero h;
		if (!readTransferHero(data, size, h)) {
			puts("-");
			continue;
		}
		printf("%d|%s|%d|%d|%d %d %d %d %d %d|%d %d %d %d %d %d %d\n", h.game, h.name, h.male, h.heroClass,
			h.str, h.dex, h.intel, h.magic, h.exp, h.level,
			h.newStr, h.newDex, h.newInt, h.newMagic, h.newExp, h.newLevel, h.newHp);
	}
	return 0;
}
'''


def ultima4(name=b'Selene', male=False, cls=5, stats=(28, 25, 27), xp=4321, hp=(350, 400), mp=27, karma=(50,) * 8, tail=b''):
    """PARTY.SAV, 502 byte: due contatori, otto personaggi da 39 byte, viveri, monete, virtu' e il resto."""
    def player(name, sex, cls, stats, xp, hp, mp):
        return struct.pack('<10H16s3B', hp[0], hp[1], xp, *stats, mp, 0, 2, 1, name, sex, cls, ord('G'))
    d = struct.pack('<II', 0, 1234) + player(name, MALE if male else FEMALE, cls, stats, xp, hp, mp)
    d += player(b'Iolo', MALE, 1, (16, 19, 13), 100, (100, 100), 13) + bytes(39) * 6
    d += struct.pack('<IH8H4H', 30000, 200, *karma, 3, 2, 5, 1)
    assert len(d) == 0x15e
    return d + bytes(502 - len(d)) + tail


def ultima5(name=b'Selene', male=False, stats=(22, 24, 26), xp=3456, hp=(150, 180), mp=26, level=6):
    """SAVED.GAM, 4192 byte: sedici personaggi da 32 byte da 0x02, il primo e' l'Avatar."""
    one = name.ljust(9, b'\0') + bytes([MALE if male else FEMALE, ord('A'), ord('G'), *stats, mp])
    one += struct.pack('<HHHB', hp[0], hp[1], xp, level)
    return (b'\0\0' + one).ljust(0x22, b'\0') + bytes(4192 - 0x22)


def scummvm(party):
    """Un salvataggio di Ultima IV fatto con ScummVM: gli stessi byte, i mostri, poi la coda di ScummVM."""
    d = party[:-4] + b'MONS' + bytes(256)
    tail = b'SVMCR\0\x04' + struct.pack('<IHI', 24 << 24 | 12 << 16 | 2026, 12 << 8 | 30, 3600)
    return d + tail + b'\x05prova\0' + struct.pack('<I', len(d))


# --- le regole dell'originale (U.EXE, 1263:01fd, 0233, 02d4) ---------------------------------------------------
def attribute(x):
    return x if x <= 9 else (x - 9) // 2 + 10 if x < 30 else (x - 30) // 4 + 20


def ultima6(stats, xp, four):
    s, d, i = map(attribute, stats) if four else stats
    level, n = 1, xp // 1000
    while n > 0:
        level, n = level + 1, n >> 1
    return s, d, i, i * 2, xp // 10, level, level * 30


def expected(game, name, male, cls, stats, mp, xp, level):
    return '%d|%s|%d|%d|%d %d %d %d %d %d|%d %d %d %d %d %d %d' % (
        (game, name, male, cls) + tuple(stats) + (mp, xp, level) + ultima6(stats, xp, game == 4))


def source(name):
    """Un file di scummvm-it/; se manca, le sue righe nuove come le da' la patch."""
    path = os.path.join(u6it.ROOT, 'scummvm-it', *name.split('/'))
    if os.path.isfile(path):
        return open(path, encoding='latin-1').read()
    text = open(PATCH, encoding='latin-1', newline='\n').read()
    part = text.split('diff --git a/%s ' % name, 1)[1].split('\ndiff --git ', 1)[0]
    return ''.join(ln[1:] + '\n' for ln in part.split('\n@@ ', 1)[1].split('\n')[1:] if ln[:1] in ('+', ' '))


def compile_rules(cxx, tmp):
    with open(os.path.join(tmp, 'hero_transfer_rules.h'), 'w', encoding='latin-1') as f:
        f.write(source(RULES))
    src, exe = os.path.join(tmp, 'prova.cpp'), os.path.join(tmp, 'prova')
    with open(src, 'w') as f:
        f.write(HARNESS)
    cmd = [cxx, '-std=c++11', '-Wall', '-Wextra', '-Werror', '-o', exe, src]
    # con i controlli della memoria, se il compilatore li ha
    if subprocess.run(cmd + ['-fsanitize=address,undefined'], stderr=subprocess.DEVNULL).returncode:
        subprocess.run(cmd, check=True)
    return exe


def cases():
    """(che cosa, i byte, la riga attesa)."""
    out = [
        ('Ultima IV', ultima4(), expected(4, 'Selene', 0, 5, (28, 25, 27), 27, 4321, 4)),
        ('Ultima IV, un Avatar', ultima4(karma=(0,) * 8), expected(4, 'Selene', 0, AVATAR, (28, 25, 27), 27, 4321, 4)),
        # il difetto dell'originale: con le ultime quattro virtu' e gli oggetti a zero diceva «Avatar»
        ('Ultima IV, mezza via', ultima4(karma=(50,) * 4 + (0,) * 4), expected(4, 'Selene', 0, 5, (28, 25, 27), 27, 4321, 4)),
        ('Ultima IV con ScummVM', scummvm(ultima4()), expected(4, 'Selene', 0, 5, (28, 25, 27), 27, 4321, 4)),
        ('Ultima IV, nome lungo e minuscolo', ultima4(name=b'bartolomeo primo', male=True, cls=0),
         expected(4, 'Bartolomeo pr', 1, 0, (28, 25, 27), 27, 4321, 4)),
        ('Ultima IV, segni del nome', ultima4(name=b"D'Ar_ta[g|n."), expected(4, "D'Artagn.", 0, 5, (28, 25, 27), 27, 4321, 4)),
        ('Ultima V', ultima5(), expected(5, 'Selene', 0, AVATAR, (22, 24, 26), 26, 3456, 6)),
        ('Ultima V, nome di otto lettere', ultima5(name=b'Leonardo', male=True),
         expected(5, 'Leonardo', 1, AVATAR, (22, 24, 26), 26, 3456, 6)),
        ('Ultima IV, nessun personaggio', bytes(502), '-'),
        ('Ultima V, nessun personaggio', bytes(4192), '-'),
        ('Ultima IV senza nome', ultima4(name=b''), '-'),
        ('Ultima IV, caratteristiche impossibili', ultima4(stats=(120, 25, 27)), '-'),
        ('Ultima V, caratteristiche impossibili', ultima5(stats=(31, 24, 26)), '-'),
        ('file troncato', ultima4()[:0x157], '-'),
        ('file vuoto', b'', '-'),
        ('un testo', b'Questo non e\' un salvataggio. ' * 40, '-'),
    ]
    rnd = random.Random(6)
    for n in range(300):
        st, xp = tuple(rnd.randint(1, 50) for _ in range(3)), rnd.choice((rnd.randint(0, 9999), 999, 1000, 1999, 2000, 9999))
        hp, cls, male = rnd.randint(1, 9999), rnd.randint(0, 7), rnd.random() < .5
        out.append(('Ultima IV a caso %d' % n, ultima4(b'Dupre', male, cls, st, xp, (1, hp), 9),
                    expected(4, 'Dupre', male, cls, st, 9, xp, hp // 100)))
        st, lv = tuple(rnd.randint(1, 30) for _ in range(3)), rnd.randint(1, 8)
        out.append(('Ultima V a caso %d' % n, ultima5(b'Shamino', male, st, xp, (1, hp), 9, lv),
                    expected(5, 'Shamino', male, AVATAR, st, 9, xp, lv)))
    for n in range(20000):      # byte a caso: mai un eroe, mai un guasto
        out.append(('byte a caso %d' % n, rnd.randbytes(rnd.choice((502, 4192, rnd.randint(0, 700)))), '-'))
    return out


def rules():
    cxx = shutil.which('g++') or shutil.which('c++')
    if not cxx:
        print('regole del motore non provate: manca un compilatore C++')
        return 0
    todo = cases()
    with tempfile.TemporaryDirectory() as tmp:
        exe = compile_rules(cxx, tmp)
        r = subprocess.run([exe], input=b''.join(struct.pack('<I', len(d)) + d for _, d, _ in todo),
                           stdout=subprocess.PIPE, check=True)
    got = r.stdout.decode('latin-1').split('\n')[:-1]
    bad = [(w, e, g) for (w, _, e), g in zip(todo, got) if e != g]
    if len(got) != len(todo):
        bad.append(('numero di risposte', len(todo), len(got)))
    for what, want, have in bad[:10]:
        print('%s:\n  atteso   %s\n  ottenuto %s' % (what, want, have))
    print('%d salvataggi finti letti, %d sbagliati' % (len(todo), len(bad)))
    return len(bad)


def texts():
    """Le frasi inglesi delle schermate hanno tutte una traduzione nella tabella delle scene."""
    lua = source(INTRO)
    a, b = lua.index('local function vellum_button('), lua.index('local function ack_header(')
    lua = re.sub(r'--[^\n]*', '', lua[a:b])
    known = {e.msgid for name in ('scummvm_extra.po', 'narrazione.po')
             for e in u6po.read(os.path.join(u6it.TRAD, name)).values()
             if e.msgstr or e.msgid == 'Avatar'}
    # chiavi, file e nomi dei giochi non si traducono
    bad = [s for s in re.findall(r'"((?:[^"\\]|\\.)*)"', lua)
           if re.search(r'[A-Z][a-z]|[A-Z]{3}', s) and not re.fullmatch(r'(, )?Ultima [IV]+', s) and s not in known]
    for s in bad:
        print('senza traduzione: %r' % s)
    return len(bad)


def write(folder):
    os.makedirs(folder, exist_ok=True)
    for name, data in (('ultima4/PARTY.SAV', ultima4()), ('ultima5/SAVED.GAM', ultima5(b'Leonardo', True)),
                       ('scummvm/ultima4.001', scummvm(ultima4(b'Mariah', False, 0, (15, 20, 40), 900, (80, 100), 80))),
                       ('scummvm/ultima4.002', scummvm(ultima4(b'Geoffrey', True, 2, (45, 30, 12), 9999, (800, 800), 0,
                                                               (0,) * 8))),
                       ('altro/PARTY.SAV', bytes(502))):
        path = os.path.join(folder, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            f.write(data)
        print(path)


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--scrivi':
        write(sys.argv[2])
    elif len(sys.argv) > 1:
        sys.exit(__doc__)
    else:
        sys.exit(1 if texts() + rules() else 0)
