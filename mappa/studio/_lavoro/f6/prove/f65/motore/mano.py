#!/usr/bin/env python3
"""Una prova in ScummVM guidata a mano (per il fuoco fatuo, che si muove): stesse copie e stessi binari di svm.py.

    python3 mano.py avvia SCENARIO ETICHETTA BINARIO   # genera, copia, avvia; il PID in SCRATCH/mano_ETICHETTA/pid
    python3 mano.py tasti ETICHETTA t Right type:sedu Return sleep:2 ...
    python3 mano.py foto ETICHETTA NOME                # schermata ritagliata in esiti/ETICHETTA/NOME.png
    python3 mano.py ferma ETICHETTA [ATTORI...]         # aspetta l'autosalvataggio, raccoglie gli esiti, chiude per PID

Gli esiti vanno in esiti/ETICHETTA/ come quelli di svm.py (esito.json, conversazioni, registro degli eventi).
"""
import glob
import json
import os
import shutil
import signal
import subprocess
import sys
import time

import svm


def cartelle(et):
    return os.path.join(svm.SCRATCH, 'mano_' + et), os.path.join(svm.ESITI, et)


def avvia(scen, et, binario, autosave):
    lavoro, dest = cartelle(et)
    for d in (lavoro, dest):
        if os.path.exists(d):
            shutil.rmtree(d)
        os.makedirs(d)
    gioco = os.path.join(lavoro, 'gioco')
    if not os.path.isabs(scen) and '/' in scen:
        scen = os.path.join(svm.QUI, scen)
    r = subprocess.run([sys.executable, os.path.join(svm.BANCO, 'banco.py'), 'genera', scen, '--out', gioco, '--gioco'],
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stdout + r.stderr)
    open(os.path.join(dest, 'banco.txt'), 'w').write(r.stdout)
    for d in ('saves', 'telemetria', 'conversazioni', 'xdg/data', 'xdg/cache', 'xdg/config'):
        os.makedirs(os.path.join(lavoro, d), exist_ok=True)
    cfg = os.path.join(lavoro, 'cfg.ini')
    # di notte, senza luce, i fuochi fatui non si vedono: il buio si toglie solo dallo schermo (N:screen/screen.cpp:48-56;
    # la chiave del dominio del gioco passa a Configuration::load, N:conf/configuration.cpp:304-320)
    open(cfg, 'w').write(svm.CFG.format(saves=os.path.join(lavoro, 'saves'), dir=lavoro, gioco=gioco, autosave=autosave)
                         + 'general/lighting=none\n')
    binp = os.path.join(lavoro, 'scummvm')
    shutil.copy2(svm.BINARI[binario], binp)
    vivo = os.path.join(lavoro, 'vivo.json')
    env = dict(os.environ, DISPLAY=svm.DISPLAY, SDL_AUDIODRIVER='dummy',
               XDG_DATA_HOME=os.path.join(lavoro, 'xdg/data'), XDG_CACHE_HOME=os.path.join(lavoro, 'xdg/cache'),
               XDG_CONFIG_HOME=os.path.join(lavoro, 'xdg/config'), U6_LIVE_STATE=vivo,
               U6_TELEMETRIA=os.path.join(lavoro, 'telemetria'), U6_CONVERSAZIONI=os.path.join(lavoro, 'conversazioni'),
               U6_PREFERENZE=os.path.join(lavoro, 'telemetria'))
    px = svm.xvfb()
    p = subprocess.Popen([binp, '-c', cfg, '--logfile=' + os.path.join(lavoro, 'log.txt'), '--save-slot=1', 'ultima6'],
                         env=env, stdout=open(os.path.join(lavoro, 'out.txt'), 'w'), stderr=subprocess.STDOUT,
                         start_new_session=True)
    json.dump({'pid': p.pid, 'xvfb': px, 'binario': binario, 'sha1': svm.sha1(svm.BINARI[binario])[:12],
               'scenario': scen, 'avvio': time.time(), 'autosave': autosave}, open(os.path.join(lavoro, 'stato.json'), 'w'))
    for _ in range(60):
        if os.path.exists(vivo):
            break
        time.sleep(0.5)
    time.sleep(3)
    shutil.copy2(vivo, os.path.join(dest, 'vivo_prima.json'))
    print('avviato', p.pid)


def main(a):
    cmd = a[0]
    if cmd == 'avvia':
        avvia(a[1], a[2], a[3], int(a[4]) if len(a) > 4 else 600)
        return
    et = a[1]
    lavoro, dest = cartelle(et)
    stato = json.load(open(os.path.join(lavoro, 'stato.json')))
    w = svm.finestra()
    if cmd == 'tasti':
        svm.tasti(w, a[2:], dest, '')
        open(os.path.join(dest, 'tasti.txt'), 'a').write(' '.join(a[2:]) + '\n')
    elif cmd == 'foto':
        svm.schermata(w, os.path.join(dest, a[2] + '.png'))
        print(os.path.join(dest, a[2] + '.png'))
    elif cmd == 'ferma':
        attori = [int(x) for x in a[2:]]
        saves = os.path.join(lavoro, 'saves')
        prima = time.time()
        esito = {'caso': et, 'binario': stato['binario'], 'sha1': stato['sha1'], 'scenario': stato['scenario']}
        fatto = None
        for _ in range(int((stato['autosave'] + 30) / 0.5)):
            cand = [p for p in glob.glob(os.path.join(saves, '*')) if os.path.getmtime(p) > prima]
            if cand:
                time.sleep(1.5)
                fatto = svm.leggi_autosalvataggio(saves)
                break
            time.sleep(0.5)
        vivo = os.path.join(lavoro, 'vivo.json')
        shutil.copy2(vivo, os.path.join(dest, 'vivo_dopo.json'))
        esito['vivo_prima'] = json.load(open(os.path.join(dest, 'vivo_prima.json')))
        esito['vivo_dopo'] = json.load(open(vivo))
        if fatto:
            p, ol, inv = fatto
            esito['salvataggio'] = os.path.basename(p)
            esito['karma_salvato'] = ol[svm.banco.O_KARMA]
            esito['inventari'] = {str(x): inv.get(x, []) for x in attori}
            esito['flag_salvati'] = {str(x): ol[svm.banco.O_FLAG + x] for x in attori}
        else:
            esito['errore_salvataggio'] = 'nessun autosalvataggio'
        svm.schermata(w, os.path.join(dest, '99_fine.png'))
        try:
            os.killpg(stato['pid'], signal.SIGTERM)
        except ProcessLookupError:
            pass
        time.sleep(2)
        for sub in ('telemetria', 'conversazioni'):
            for f in glob.glob(os.path.join(lavoro, sub, '**', '*'), recursive=True):
                if os.path.isfile(f) and not f.endswith('preferenze'):
                    shutil.copy2(f, os.path.join(dest, os.path.relpath(f, lavoro).replace('/', '__')))
        for f in ('log.txt', 'out.txt'):
            if os.path.exists(os.path.join(lavoro, f)):
                shutil.copy2(os.path.join(lavoro, f), os.path.join(dest, f))
        esito['tasti'] = open(os.path.join(dest, 'tasti.txt')).read().split('\n') if os.path.exists(
            os.path.join(dest, 'tasti.txt')) else []
        esito['eventi'] = svm.eventi(dest)
        json.dump(esito, open(os.path.join(dest, 'esito.json'), 'w'), indent=1, ensure_ascii=False)
        if stato.get('xvfb'):
            os.kill(stato['xvfb'], signal.SIGTERM)
        shutil.rmtree(lavoro, ignore_errors=True)
        svm.mostra(et)


if __name__ == '__main__':
    main(sys.argv[1:])
