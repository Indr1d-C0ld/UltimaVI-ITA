#!/usr/bin/env python3
"""dat_correzione.py SORGENTE_DIR OUT_DIR: una copia di SORGENTE_DIR/ultima.dat (per esempio quella con la traccia di
dat_traccia.py) con la correzione proposta dal collaudo ScummVM della F6.7 per la memoria dei tentativi d'arrivo
(u6/actor.lua, g_walk_in_tried): actor_walk_in_reset() la svuota, e load_game() di u6/init.lua la chiama a ogni
caricamento. Solo per provare la correzione in scratch: il dat vero e i sorgenti non si toccano."""
import os
import shutil
import sys
import zipfile

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
shutil.copy(os.path.join(src, 'fonts.dat'), os.path.join(out, 'fonts.dat'))
with zipfile.ZipFile(os.path.join(src, 'ultima.dat')) as zin, \
        zipfile.ZipFile(os.path.join(out, 'ultima.dat'), 'w', zipfile.ZIP_DEFLATED) as zout:
    for info in zin.infolist():
        data = zin.read(info.filename)
        if info.filename == 'ultima6/scripts/u6/actor.lua':
            s = data.decode('latin-1')
            a = 'local g_walk_in_tried = {}\n'
            assert s.count(a) == 1
            s = s.replace(a, a + 'function actor_walk_in_reset()\n   for k in pairs(g_walk_in_tried) do g_walk_in_tried[k] = nil end\nend\n')
            data = s.encode('latin-1')
        elif info.filename == 'ultima6/scripts/u6/init.lua':
            s = data.decode('latin-1')
            a = 'function load_game()\n'
            assert s.count(a) == 1
            s = s.replace(a, a + '\tif actor_walk_in_reset then actor_walk_in_reset() end\n')
            data = s.encode('latin-1')
        zout.writestr(info, data)
print('scritto', out)
