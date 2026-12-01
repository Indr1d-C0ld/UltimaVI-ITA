#!/usr/bin/env python3
"""mano65.py: una partita del collaudo ScummVM F6.5 guidata a mano (come col65.py, ma i tasti si danno a pezzi).

    python3 mano65.py avvia NOME SCENARIO [--annida OBJ@ATTORE] [--autosave N] [--luce]
    python3 mano65.py k NOME TASTO...          (tasti come in col65.py: sleep:N, type:T, avanti:N, shot:F, congedo, ...)
    python3 mano65.py vivo NOME [PNG...]       (karma, compagnia, dialogo, flag dei PNG, oggetti interessanti)
    python3 mano65.py ferma NOME               (ScummVM e poi il cronista per PID; esiti in esiti/NOME/ come col65.py)

Stesse cartelle di col65.py: SCRATCH/run/NOME (gioco, sito di prova, configurazione), esiti/NOME.
"""
import json
import os
import shutil
import signal
import subprocess
import sys
import time

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import col65  # noqa: E402


def lavoro(nome):
    return os.path.join(col65.SCRATCH, 'run', nome)


def avvia(nome, scen, annida=None, autosave=3000, luce=False):
    lv = lavoro(nome)
    if os.path.exists(lv):
        shutil.rmtree(lv)
    os.makedirs(lv)
    sc = col65.scenario_percorso(scen)
    sg = os.path.join(lv, 'sg')
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        col65.prepara_f65a.main([sc, sg] + (['--annida', annida] if annida else []))
    gioco = os.path.join(lv, 'gioco')
    shutil.copytree(col65.BUILD, gioco, ignore=shutil.ignore_patterns('SAVEGAME'))
    shutil.copytree(os.path.join(sg, 'SAVEGAME'), os.path.join(gioco, 'SAVEGAME'))
    sito = os.path.join(lv, 'sito')
    col65.sito_di_prova(sito)
    W = os.path.join(sito, 'privato')
    saves = os.path.join(lv, 'saves')
    for d in ('saves', 'xdg/data', 'xdg/cache', 'xdg/config'):
        os.makedirs(os.path.join(lv, d), exist_ok=True)
    cfg = os.path.join(lv, 'cfg.ini')
    # --luce: il buio della notte tolto solo dallo schermo, come mano.py dell'agente del motore (general/lighting=none)
    open(cfg, 'w').write(col65.CFG.format(saves=saves, dir=lv, gioco=gioco, autosave=autosave)
                         + ('general/lighting=none\n' if luce else ''))
    binp = os.path.join(lv, 'scummvm')
    shutil.copy2(col65.BINARIO, binp)
    vivo = os.path.join(W, 'vivo.json')
    env = dict(col65.ENV, SDL_AUDIODRIVER='dummy', XDG_DATA_HOME=os.path.join(lv, 'xdg/data'),
               XDG_CACHE_HOME=os.path.join(lv, 'xdg/cache'), XDG_CONFIG_HOME=os.path.join(lv, 'xdg/config'),
               U6_LIVE_STATE=vivo, U6_TELEMETRIA=os.path.join(W, 'telemetria'),
               U6_CONVERSAZIONI=os.path.join(W, 'conversazioni'), U6_PREFERENZE=os.path.join(W, 'telemetria'))
    cron = subprocess.Popen([sys.executable, os.path.join(col65.PROGETTO, 'mappa/cronista.py'), '--sito', sito],
                            stdout=open(os.path.join(lv, 'cronista.log'), 'w'), stderr=subprocess.STDOUT,
                            start_new_session=True)
    time.sleep(1)
    proc = subprocess.Popen([binp, '-c', cfg, '--logfile=' + os.path.join(lv, 'log.txt'), '--save-slot=1', 'ultima6'],
                            env=env, stdout=open(os.path.join(lv, 'out.txt'), 'w'), stderr=subprocess.STDOUT,
                            start_new_session=True)
    json.dump({'scummvm': proc.pid, 'cronista': cron.pid, 'scenario': scen, 'sha1': col65.sha1(binp)[:12]},
              open(os.path.join(lv, 'pid.json'), 'w'))
    for _ in range(80):
        if os.path.exists(vivo):
            break
        time.sleep(0.5)
    time.sleep(5)
    os.makedirs(os.path.join(col65.ESITI, nome), exist_ok=True)
    shutil.copy2(vivo, os.path.join(col65.ESITI, nome, 'vivo_prima.json'))
    print('avviato', nome, 'ScummVM', proc.pid, 'cronista', cron.pid)


def k(nome, seq):
    w = col65.finestra()
    dest = os.path.join(col65.ESITI, nome)
    os.makedirs(dest, exist_ok=True)
    log = []
    col65.tasti(w, seq, dest, os.path.join(lavoro(nome), 'sito', 'privato', 'vivo.json'), log)
    with open(os.path.join(dest, 'tasti.txt'), 'a') as f:
        f.write(' '.join(log) + '\n')


def vivo(nome, png):
    v = json.load(open(os.path.join(lavoro(nome), 'sito', 'privato', 'vivo.json')))
    print('ora', v.get('ora'), 'karma', v.get('karma'), 'dialogo', v.get('dialogo'),
          'compagnia', [(c.get('n'), c.get('nome'), c.get('pf')) for c in v.get('compagnia', [])])
    f = v.get('flag', '')
    for n in png:
        print('  flag %s = 0x%s' % (n, f[2 * int(n):2 * int(n) + 2]))
    print('  oggetti', [o for o in v.get('inventario', []) if o[0] in col65.INTERESSANTI])


def ferma(nome):
    lv = lavoro(nome)
    p = json.load(open(os.path.join(lv, 'pid.json')))
    dest = os.path.join(col65.ESITI, nome)
    os.makedirs(dest, exist_ok=True)
    W = os.path.join(lv, 'sito', 'privato')
    shutil.copy2(os.path.join(W, 'vivo.json'), os.path.join(dest, 'vivo_dopo.json'))
    for pid, attesa in ((p['scummvm'], 15), (p['cronista'], 90)):
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            continue
        for _ in range(attesa * 2):
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                break
            if os.path.exists('/proc/%d/stat' % pid) and open('/proc/%d/stat' % pid).read().split()[2] == 'Z':
                break
            time.sleep(0.5)
        else:
            os.kill(pid, signal.SIGKILL)
        if pid == p['scummvm']:
            time.sleep(4)
    esito = {'caso': nome, 'scenario': p['scenario'], 'binario_sha1': p['sha1'], 'a_mano': True}
    esito['cronista'] = col65.estrai(os.path.join(lv, 'sito'), dest)
    esito['cronista_log'] = open(os.path.join(lv, 'cronista.log')).read()[-3000:]
    resti = os.listdir(os.path.join(W, 'telemetria')) + os.listdir(os.path.join(W, 'conversazioni'))
    esito['resti_non_assorbiti'] = [r for r in resti if r.startswith(('SEG-', 'CONV-'))]
    vp = json.load(open(os.path.join(dest, 'vivo_prima.json')))
    vd = json.load(open(os.path.join(dest, 'vivo_dopo.json')))
    esito['karma'] = [vp.get('karma'), vd.get('karma')]
    esito['compagnia_cambia'] = [[list(kk), d] for kk, d in col65.differenze(vp, vd)]
    for fn in ('log.txt', 'out.txt'):
        if os.path.exists(os.path.join(lv, fn)):
            shutil.copy2(os.path.join(lv, fn), os.path.join(dest, fn))
    if os.path.exists(os.path.join(W, 'diario_gioco.txt')):
        shutil.copy2(os.path.join(W, 'diario_gioco.txt'), os.path.join(dest, 'diario_gioco.txt'))
    esito['salvataggi'] = sorted(os.listdir(os.path.join(lv, 'saves')))
    json.dump(esito, open(os.path.join(dest, 'esito.json'), 'w'), indent=1, ensure_ascii=False)
    col65.scrivi_testi(esito, dest)
    shutil.rmtree(lv, ignore_errors=True)
    print('fermato', nome)


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == 'avvia':
        ann = a[a.index('--annida') + 1] if '--annida' in a else None
        au = int(a[a.index('--autosave') + 1]) if '--autosave' in a else 3000
        avvia(a[1], a[2], ann, au, '--luce' in a)
    elif a[0] == 'k':
        k(a[1], a[2:])
    elif a[0] == 'vivo':
        vivo(a[1], a[2:])
    elif a[0] == 'ferma':
        ferma(a[1])
    else:
        sys.exit(__doc__)
