#!/usr/bin/env python3
"""dat_diag.py SORGENTE_DIR OUT_DIR ATTORE: una copia di SORGENTE_DIR/ultima.dat (per esempio quella con la traccia di
dat_traccia.py) in cui actor_update_all (u6/actor.lua) scrive nel registro, per l'attore chiesto, un evento «uso» con
cosa «diag» a ogni giro: ramo (v vicino, l lontano), punti movimento, lavoro, var_C e var_A. Solo per capire, nelle prove
delle correzioni del motore F6.7 (fix-motore), chi muove un PNG; il dat vero non si tocca. traccia.py non le legge:
grep '"diag"' nei SEG-*.jsonl."""
import os
import shutil
import sys
import zipfile

src, out, att = sys.argv[1], sys.argv[2], int(sys.argv[3])
os.makedirs(out, exist_ok=True)
shutil.copy(os.path.join(src, 'fonts.dat'), os.path.join(out, 'fonts.dat'))
A = '                  if abs(actor.x - var_C) > 0x27 or abs(actor.y - var_A) > 0x27 then\n'
H = ('                  if telemetria and i == %d then telemetria("uso", {cosa = "diag", o = clock_get_hour() * 100 + clock_get_minute(), '
     'b = ((abs(actor.x - var_C) > 0x27 or abs(actor.y - var_A) > 0x27) and "l" or "v"), mp = actor.mpts, w = actor.wt, '
     'ax = actor.x, vc = var_C, va = var_A}) end\n' % att)
with zipfile.ZipFile(os.path.join(src, 'ultima.dat')) as zin, \
        zipfile.ZipFile(os.path.join(out, 'ultima.dat'), 'w', zipfile.ZIP_DEFLATED) as zout:
    for info in zin.infolist():
        data = zin.read(info.filename)
        if info.filename == 'ultima6/scripts/u6/actor.lua':
            s = data.decode('latin-1')
            assert s.count(A) == 1
            s = s.replace(A, H + A)
            data = s.encode('latin-1')
        zout.writestr(info, data)
print('scritto', out)
