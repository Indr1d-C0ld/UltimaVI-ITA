#!/usr/bin/env python3
"""dat_traccia.py OUT_DIR [ATTORI]: una COPIA di scummvm-it/dati (ultima.dat e fonts.dat) in OUT_DIR, con u6/actor.lua
che a ogni avanzamento del tempo scrive nel registro degli eventi (SEG-*.jsonl in U6_TELEMETRIA) un evento «uso» con cosa «traccia»
con g (giorno del mese), o (ora*100+minuto) e, per ogni attore n, i campi xn, yn, zn e wn (il lavoro). Attori di serie:
1 13 14 15 26 100 110 133 134 135 136 137 180. Solo per le prove (F6.7, lavoro motore 1): la traccia minuto per minuto,
come le letture della memoria dell'originale di ../../agende/dos_arrivo.py. Il dat vero non si tocca. La Lua di ScummVM non ha
io.stderr (common/lua/liolib.cpp): la traccia passa dal registro, e traccia.py la legge.
La riga si scrive subito dopo clock_inc in advance_time, prima di update_actor_schedules: dice dove stanno gli
attori quando l'orologio arriva a quel minuto.
Uso con svm.sh: DATI=OUT_DIR svm.sh avvia NOME. Con DAT_SORGENTE=FILE parte da un altro ultima.dat (per esempio quello
di prima della F6.7, per il confronto)."""
import os
import shutil
import sys
import zipfile

DATI = '/data/claude/ultima6/scummvm-it/dati'
SORGENTE = os.environ.get('DAT_SORGENTE') or os.path.join(DATI, 'ultima.dat')  # un altro ultima.dat di partenza
out = sys.argv[1]
attori = [int(a) for a in sys.argv[2:]] or [1, 13, 14, 15, 26, 100, 110, 133, 134, 135, 136, 137, 180]
os.makedirs(out, exist_ok=True)
shutil.copy(os.path.join(DATI, 'fonts.dat'), os.path.join(out, 'fonts.dat'))
HOOK = '''
	if telemetria then -- TRACCIA (prove F6.7, dat_traccia.py)
		local t = {cosa = "traccia", g = clock_get_day(), o = clock_get_hour() * 100 + clock_get_minute()}
		for _, n in ipairs({%s}) do
			local a = Actor.get(n)
			t["x" .. n] = a.x
			t["y" .. n] = a.y
			t["z" .. n] = a.z
			t["w" .. n] = a.wt
		end
		telemetria("uso", t) -- un tipo che il registro conosce (TELEMETRY_TYPES)
	end
''' % ', '.join(str(a) for a in attori)
with zipfile.ZipFile(SORGENTE) as zin, \
        zipfile.ZipFile(os.path.join(out, 'ultima.dat'), 'w', zipfile.ZIP_DEFLATED) as zout:
    for info in zin.infolist():
        data = zin.read(info.filename)
        if info.filename == 'ultima6/scripts/u6/actor.lua':
            s = data.decode('latin-1')
            a = '\tclock_inc(num_turns)\n'
            assert s.count(a) == 1
            s = s.replace(a, a + HOOK)
            data = s.encode('latin-1')
        zout.writestr(info, data)
print('scritto', out)
