#!/usr/bin/env python3
"""F6.5, consegne, Charlotte e Mortude (dialoghi-a): una prova nella ScummVM di scummvm-it dall'inizio alla fine.

Sul modello di f6/prove/f65/motore/svm.py (dell'agente del motore, qui riscritto per le cartelle di questo lavoro):
il SAVEGAME dello scenario (prepara_f65a.py, anche --annida) in una copia usa e getta della build di prova (BUILD di
dos.py, di serie SCRATCH/build), una COPIA del binario (SCRATCH/scummvm, sha1 nell'esito), configurazione, salvataggi,
cartelle XDG, vivo.json, registro degli eventi e conversazioni tutti in scratch, sul display di dos.py (:71). La partita
si carica dallo slot «Salvataggio Originale» (--save-slot=1). I tasti vanno alla finestra con xdotool ('avanti:N' sono N
spazi per le attese e poi N cancellazioni, come in svm.py); dopo il dialogo ScummVM scrive da se' l'autosalvataggio
(autosave_period), da cui si leggono karma, flag e gli inventari dei personaggi. vivo.json da' gli oggetti della
compagnia prima e dopo; le battute dette vengono dalle conversazioni registrate (U6_CONVERSAZIONI). Esito in
uscite/NOME_svm.txt e .json, con le schermate. ScummVM si chiude per PID; la copia in scratch si cancella.

    python3 prova_svm.py NOME SCENARIO [--annida OBJ@ATTORE] [--attori 2,75] [--uscite DIR] -- tasti...
"""
import glob
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from collections import Counter

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.path.insert(0, '/data/claude/ultima6/mappa')
import dos  # noqa: E402
import prepara_f65a  # noqa: E402
import salvataggi  # noqa: E402
banco = dos.banco

BINARIO = os.environ.get('SVM_BINARIO', os.path.join(dos.SCRATCH, 'scummvm'))
CFG = """[scummvm]
gui_browser_native=false
filtering=false
mute=true
music_driver=null
confirm_exit=false
gfx_mode=opengl
fullscreen=false
aspect_ratio=false
last_window_width=640
last_window_height=480
gui_language=it_IT
savepath={saves}
screenshotpath={dir}
themepath=/data/claude/ultima6/scummvm-it/gui/themes
versioninfo=2.9.0
autosave_period={autosave}

[ultima6]
description=Ultima VI prove F6.5a
engineid=ultima
gameid=ultima6
path={gioco}
extrapath=/data/claude/ultima6/scummvm-it/dati
guioptions=lang_Italian
skip_intro=true
"""
ENV = dict(os.environ, DISPLAY=dos.DISPLAY)


def finestra():
    for _ in range(60):
        r = subprocess.run(['xdotool', 'search', '--class', 'scummvm'], env=ENV, capture_output=True, text=True)
        w = r.stdout.split()
        if w:
            return w[-1]
        time.sleep(0.5)
    return None


def schermata(w, dest):
    g = subprocess.run(['xdotool', 'getwindowgeometry', '--shell', w], env=ENV, capture_output=True, text=True).stdout
    d = dict(x.split('=') for x in g.split() if '=' in x)
    crop = '%sx%s+%s+%s' % (d.get('WIDTH', 640), d.get('HEIGHT', 480), d.get('X', 0), d.get('Y', 0))
    subprocess.run(['import', '-window', 'root', '-crop', crop, '+repage', dest], env=ENV, capture_output=True)


def tasti(w, seq, cartella, nome):
    subprocess.run(['xdotool', 'windowfocus', '--sync', w], env=ENV, capture_output=True)
    for t in seq:
        if t.startswith('sleep:'):
            time.sleep(float(t[6:]))
        elif t.startswith('type:'):
            subprocess.run(['xdotool', 'type', '--delay', '120', '--window', w, t[5:]], env=ENV)
            time.sleep(0.3)
        elif t.startswith('avanti:'):
            n = int(t[7:])
            tasti(w, ['space', 'sleep:0.6'] * n + ['BackSpace'] * n, cartella, nome)
        elif t.startswith('shot:'):
            schermata(w, os.path.join(cartella, '%s_%s.png' % (nome, t[5:])))
        else:
            subprocess.run(['xdotool', 'keydown', '--window', w, t], env=ENV)
            time.sleep(0.08)
            subprocess.run(['xdotool', 'keyup', '--window', w, t], env=ENV)
            time.sleep(0.35)


def inventari(blocco):
    with tempfile.NamedTemporaryFile(delete=False) as f:
        f.write(blocco)
        p = f.name
    try:
        b = banco.Blocco(p)
    finally:
        os.remove(p)
    out = {}

    def giu(n, a, dentro):
        out.setdefault(a, []).append((n.obj, n.r[7], n.quantita, dentro))
        for f in n.figli:
            giu(f, a, dentro + 1)
    for r in b.radici:
        giu(r, r.x, 0)
    return out


def differenze(prima, dopo):
    def conta(v):
        c = Counter()
        for o in v.get('inventario', []):
            c[(o[0], o[1] if o[0] not in banco.IMPILABILI else 0, o[3])] += o[2] if o[0] in banco.IMPILABILI else 1
        return c
    a, b = conta(prima), conta(dopo)
    return sorted((k, b[k] - a[k]) for k in set(a) | set(b) if a[k] != b[k])


def main(argv):
    if '--' not in argv:
        sys.exit(__doc__)
    i = argv.index('--')
    opz, seq = argv[:i], argv[i + 1:]
    nome, scen = opz[0], opz[1]
    attori = [int(x) for x in opz[opz.index('--attori') + 1].split(',')] if '--attori' in opz else [1, 2]
    uscite = opz[opz.index('--uscite') + 1] if '--uscite' in opz else os.path.join(dos.SCRATCH, 'esiti_svm')
    os.makedirs(uscite, exist_ok=True)
    lavoro = os.path.join(dos.SCRATCH, 'svm_run', nome)
    if os.path.exists(lavoro):
        shutil.rmtree(lavoro)
    os.makedirs(lavoro)
    sg = os.path.join(lavoro, 'sg')
    pa = [scen, sg]
    if '--annida' in opz:
        pa += ['--annida', opz[opz.index('--annida') + 1]]
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        prepara_f65a.main(pa)
    gioco = os.path.join(lavoro, 'gioco')
    shutil.copytree(dos.BUILD, gioco, ignore=shutil.ignore_patterns('SAVEGAME'))
    shutil.copytree(os.path.join(sg, 'SAVEGAME'), os.path.join(gioco, 'SAVEGAME'))
    saves = os.path.join(lavoro, 'saves')
    for d in ('saves', 'telemetria', 'conversazioni', 'xdg/data', 'xdg/cache', 'xdg/config'):
        os.makedirs(os.path.join(lavoro, d), exist_ok=True)
    durata = sum(float(t[6:]) if t.startswith('sleep:') else (1.3 * int(t[7:]) if t.startswith('avanti:') else 0.45)
                 for t in seq)
    autosave = int(15 + 5 + durata + 12)
    cfg = os.path.join(lavoro, 'cfg.ini')
    open(cfg, 'w').write(CFG.format(saves=saves, dir=lavoro, gioco=gioco, autosave=autosave))
    binp = os.path.join(lavoro, 'scummvm')
    shutil.copy2(BINARIO, binp)
    sha = hashlib.sha1(open(binp, 'rb').read()).hexdigest()[:12]
    vivo = os.path.join(lavoro, 'vivo.json')
    env = dict(ENV, SDL_AUDIODRIVER='dummy', XDG_DATA_HOME=os.path.join(lavoro, 'xdg/data'),
               XDG_CACHE_HOME=os.path.join(lavoro, 'xdg/cache'), XDG_CONFIG_HOME=os.path.join(lavoro, 'xdg/config'),
               U6_LIVE_STATE=vivo, U6_TELEMETRIA=os.path.join(lavoro, 'telemetria'),
               U6_CONVERSAZIONI=os.path.join(lavoro, 'conversazioni'), U6_PREFERENZE=os.path.join(lavoro, 'telemetria'))
    proc = subprocess.Popen([binp, '-c', cfg, '--logfile=' + os.path.join(lavoro, 'log.txt'), '--save-slot=1',
                             'ultima6'], env=env, stdout=open(os.path.join(lavoro, 'out.txt'), 'w'),
                            stderr=subprocess.STDOUT)
    esito = {'prova': nome, 'scenario': scen, 'binario_sha1': sha, 'tasti': seq, 'autosave_period': autosave}
    righe = []
    try:
        for _ in range(60):
            if os.path.exists(vivo):
                break
            time.sleep(0.5)
        time.sleep(5)
        w = finestra()
        if not w or not os.path.exists(vivo):
            esito['errore'] = 'la partita non si e\' caricata'
            return esito
        vp = json.load(open(vivo))
        schermata(w, os.path.join(uscite, nome + '_00_caricata.png'))
        tasti(w, seq, uscite, nome)
        prima = time.time()
        fatto = None
        for _ in range(int((autosave + 25) / 0.5)):
            cand = [p for p in glob.glob(os.path.join(saves, '*')) if os.path.getmtime(p) > prima + 0.5
                    and os.path.getsize(p) > 1000]
            if cand:
                time.sleep(1.5)
                fatto = max(cand, key=os.path.getmtime)
                break
            time.sleep(0.5)
        schermata(w, os.path.join(uscite, nome + '_99_fine.png'))
        vd = json.load(open(vivo))
        esito['karma'] = [vp.get('karma'), vd.get('karma')]
        f = vd.get('flag', '')
        esito['flag_vivo'] = {a: f[2 * a:2 * a + 2] for a in attori}
        esito['compagnia_cambia'] = [[list(k), d] for k, d in differenze(vp, vd)]
        if fatto:
            ol, (inv,), _, _ = salvataggi.leggi_scummvm(fatto)
            iv = inventari(inv)
            esito['autosalvataggio'] = os.path.basename(fatto)
            esito['karma_salvato'] = ol[banco.O_KARMA]
            esito['flag_salvati'] = {a: '0x%02x' % ol[banco.O_FLAG + a] for a in attori}
            esito['inventari_salvati'] = {a: iv.get(a, []) for a in attori}
        else:
            esito['errore_salvataggio'] = 'nessun autosalvataggio dopo i tasti'
    finally:
        try:
            os.kill(proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            os.kill(proc.pid, signal.SIGKILL)
            proc.wait()
        for fc in sorted(glob.glob(os.path.join(lavoro, 'conversazioni', '**', '*.json'), recursive=True)):
            try:
                d = json.load(open(fc, encoding='utf-8'))
            except ValueError:
                continue
            for r in d.get('righe', []):
                righe.append('%s: %s' % (r.get('chi'), r.get('testo')))
        esito['battute'] = righe
        json.dump(esito, open(os.path.join(uscite, nome + '_svm.json'), 'w'), indent=1, ensure_ascii=False)
        with open(os.path.join(uscite, nome + '_svm.txt'), 'w') as out:
            for k in ('prova', 'scenario', 'binario_sha1', 'tasti', 'karma', 'flag_vivo', 'karma_salvato', 'flag_salvati',
                      'compagnia_cambia', 'inventari_salvati', 'autosalvataggio', 'errore', 'errore_salvataggio'):
                if k in esito:
                    out.write('%s: %s\n' % (k, esito[k]))
            out.write('battute:\n')
            for r in righe:
                out.write('  %s\n' % r)
        shutil.rmtree(lavoro, ignore_errors=True)
    print(open(os.path.join(uscite, nome + '_svm.txt')).read())
    return esito


if __name__ == '__main__':
    main(sys.argv[1:])
