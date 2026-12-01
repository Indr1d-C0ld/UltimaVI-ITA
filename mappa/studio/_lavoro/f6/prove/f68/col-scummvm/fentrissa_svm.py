#!/usr/bin/env python3
# collaudo ScummVM F6.8 (15/10/2026): copia di ../fentrissa/svm.py con scratch, display, binari ed esiti miei; casi in casi_fentrissa.json
"""F6.8, la colletta di Fentrissa corretta, in ScummVM. Copia di f66/fix-generatore/svm.py (a sua volta di
f66/generatore/pb3/svm.py e di f6/prove/f65/motore/svm.py): scratch f68/fentrissa/svm, display :71, il binario della
chiusura della F6.7 copiato in scratch («f67», sha1 8f9d19113ad2). I casi (casi.json) usano gli scenari di
scenari/ e, con "build", la build di prova con la mod (tools/u6it.py build --out, in scratch) al posto di build/ul6;
senza, la copia di build/ul6 che fa il banco (la colletta dell'originale, per controllo).

Per ogni caso di casi.json: lo scenario del banco (prove/banco/banco.py genera --gioco) in una copia usa e getta di
build/ul6 (con "build", i file della build di prova al posto di quelli di build/ul6, salvo SAVEGAME), poi la ScummVM
di scummvm-it, in una COPIA del binario (BINARI), sul display :71, con configurazione, salvataggi, cartelle XDG, vivo.json, registro
degli eventi e conversazioni tutti in scratch. La partita e' il SAVEGAME del banco, caricato dallo slot «Salvataggio
Originale» (--save-slot=1). I tasti vanno alla finestra con xdotool; dopo il dialogo ScummVM scrive da se'
l'autosalvataggio (autosave_period), da cui si leggono gli inventari dei personaggi (blocco degli inventari del
salvataggio di Nuvie, letto con mappa/salvataggi.py e banco.Blocco), il karma e i flag. vivo.json da' gli oggetti
della compagnia prima e dopo. ScummVM e Xvfb si chiudono per PID.

    python3 svm.py elenco
    python3 svm.py prova CASO [CASO...] [--binari prima,dopo] [--volte N]
    python3 svm.py tutti [--binari prima,dopo]

Esiti in esiti/CASO_BINARIO_N/ (esito.json, schermate ritagliate, le righe 'scambio' e 'karma' del registro degli
eventi, la conversazione), e una riga per caso in esiti/riassunto.txt. Le copie in scratch si cancellano.
"""
import argparse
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

QUI = os.path.dirname(os.path.abspath(__file__))
SCENARI = '/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/f68/fentrissa/scenari'
PROGETTO = '/data/claude/ultima6'
BANCO = os.path.join(PROGETTO, 'mappa/studio/_lavoro/f6/prove/banco')
sys.path.insert(0, BANCO)
sys.path.insert(0, os.path.join(PROGETTO, 'mappa'))
import banco  # noqa: E402
import salvataggi  # noqa: E402

SCRATCH = '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f68/col-scummvm/fentrissa'
DISPLAY = ':82'
BINARI = {'nuovo': '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f68/col-scummvm/scummvm', 'f67': '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f68/col-scummvm/scummvm_f67'}   # collaudo F6.8: a9b258e800a7 (motore B) e 8f9d19113ad2 (chiusura F6.7)
ESITI = os.path.join(QUI, 'esiti', 'fentrissa')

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
description=Ultima VI prova F6.8 colletta di Fentrissa
engineid=ultima
gameid=ultima6
path={gioco}
extrapath=/data/claude/ultima6/scummvm-it/dati
guioptions=lang_Italian
skip_intro=true
"""


def sha1(p):
    return hashlib.sha1(open(p, 'rb').read()).hexdigest()


def xvfb():
    """Xvfb sul display :71: il mio, se non c'e' gia'; restituisce il PID da chiudere (o None)."""
    n = DISPLAY.lstrip(':')
    if os.path.exists('/tmp/.X11-unix/X%s' % n):
        return None
    p = subprocess.Popen(['Xvfb', DISPLAY, '-screen', '0', '1024x768x24', '-nolisten', 'tcp'],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    return p.pid


def finestra():
    env = dict(os.environ, DISPLAY=DISPLAY)
    for _ in range(40):
        r = subprocess.run(['xdotool', 'search', '--class', 'scummvm'], env=env, capture_output=True, text=True)
        w = [x for x in r.stdout.split() if x.strip()]
        if w:
            return w[-1]
        time.sleep(0.5)
    return None


def tasti(w, seq, cartella, nome):
    env = dict(os.environ, DISPLAY=DISPLAY)
    subprocess.run(['xdotool', 'windowfocus', '--sync', w], env=env, capture_output=True)
    for t in seq:
        if t.startswith('sleep:'):
            time.sleep(float(t[6:]))
        elif t.startswith('type:'):
            subprocess.run(['xdotool', 'type', '--delay', '120', '--window', w, t[5:]], env=env)
            time.sleep(0.3)
        elif t.startswith('avanti:'):
            # N spazi e poi N cancellazioni: gli spazi fanno proseguire fino a N attese (WAIT o pagina piena) e quelli
            # in piu', se si arriva alla domanda, si cancellano; cosi' una sequenza vale con un numero di attese che
            # cambia fra i binari (Nuvie confronta le parole chiave senza togliere gli spazi in testa)
            n = int(t[7:])
            tasti(w, ['space', 'sleep:0.6'] * n + ['BackSpace'] * n, cartella, nome)
        elif t.startswith('shot:'):
            schermata(w, os.path.join(cartella, '%s_%s.png' % (nome, t[5:])))
        else:
            subprocess.run(['xdotool', 'keydown', '--window', w, t], env=env)
            time.sleep(0.08)
            subprocess.run(['xdotool', 'keyup', '--window', w, t], env=env)
            time.sleep(0.35)


def schermata(w, dest):
    env = dict(os.environ, DISPLAY=DISPLAY)
    g = subprocess.run(['xdotool', 'getwindowgeometry', '--shell', w], env=env, capture_output=True, text=True).stdout
    d = dict(x.split('=') for x in g.split() if '=' in x)
    crop = '%sx%s+%s+%s' % (d.get('WIDTH', 640), d.get('HEIGHT', 480), d.get('X', 0), d.get('Y', 0))
    subprocess.run(['import', '-window', 'root', '-crop', crop, '+repage', dest], env=env, capture_output=True)


def inventari(blocco):
    """{attore: [(obj, qualita', quantita', dentro)]} dal blocco degli inventari di un salvataggio di Nuvie (8 byte per
    oggetto, come gli OBJBLK dell'originale: Nuvie scrive l'attore in x e il padre dei contenuti come l'originale,
    N:core/obj_manager.cpp, save_inventories e save_obj)."""
    with tempfile.NamedTemporaryFile(delete=False) as f:
        f.write(blocco)
        p = f.name
    try:
        b = banco.Blocco(p)
    finally:
        os.remove(p)
    out = {}

    def giu(n, a, dentro):
        q = n.r[7]                       # la qualita' come la tiene Nuvie (per l'oro: il byte alto della quantita')
        qt = n.quantita
        out.setdefault(a, []).append((n.obj, q, qt, dentro))
        for f in n.figli:
            giu(f, a, dentro + 1)
    for r in b.radici:
        giu(r, r.x, 0)
    return out


def leggi_autosalvataggio(saves):
    """(percorso, objlist, inventari) dell'autosalvataggio (slot 0), o None."""
    cand = [p for p in glob.glob(os.path.join(saves, '*')) if p.endswith('.000') or p.endswith('.sav')]
    cand = [p for p in cand if os.path.getsize(p) > 1000]
    if not cand:
        return None
    p = max(cand, key=os.path.getmtime)
    r = salvataggi.leggi_scummvm(p)
    if not r:
        return None
    ol, (inv,), _, _ = r
    return p, ol, inventari(inv)


def caso_corre(caso, binario, volta, tieni=False):
    nome = caso['nome']
    etichetta = '%s_%s_%d' % (nome, binario, volta)
    dest = os.path.join(ESITI, etichetta)
    if os.path.exists(dest):
        shutil.rmtree(dest)
    os.makedirs(dest)
    lavoro = os.path.join(SCRATCH, 'run_' + etichetta)
    if os.path.exists(lavoro):
        shutil.rmtree(lavoro)
    gioco = os.path.join(lavoro, 'gioco')
    os.makedirs(lavoro)
    scen = caso['scenario']
    if not os.path.isabs(scen) and not scen.startswith('scenari/') and '/' not in scen:
        pass
    elif not os.path.isabs(scen):
        scen = os.path.join(QUI, scen)
    r = subprocess.run([sys.executable, os.path.join(BANCO, 'banco.py'), 'genera', scen, '--out', gioco, '--gioco'],
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit('banco: %s %s' % (r.stdout, r.stderr))
    open(os.path.join(dest, 'banco.txt'), 'w').write(r.stdout)
    if caso.get('build'):
        # una build di prova (tools/u6it.py build --out, in scratch) al posto dei file di build/ul6, salvo SAVEGAME
        b = os.path.join(SCRATCH, caso['build'])
        for f in os.listdir(b):
            if f != 'SAVEGAME' and os.path.isfile(os.path.join(b, f)):
                shutil.copy2(os.path.join(b, f), os.path.join(gioco, f))
        esito_build = {'build': b, 'CONVERSE.A': sha1(os.path.join(b, 'CONVERSE.A'))[:12]}
        open(os.path.join(dest, 'build.txt'), 'w').write(json.dumps(esito_build) + '\n')
    saves = os.path.join(lavoro, 'saves')
    for d in ('saves', 'telemetria', 'conversazioni', 'xdg/data', 'xdg/cache', 'xdg/config'):
        os.makedirs(os.path.join(lavoro, d), exist_ok=True)
    cfg = os.path.join(lavoro, 'cfg.ini')
    # l'autosalvataggio: ScummVM ci prova ogni autosave_period secondi dall'avvio; se in quel momento non si puo'
    # salvare (durante un dialogo) rimanda di 5 minuti (engines/engine.cpp, saveAutosaveIfEnabled). Il periodo va
    # quindi oltre la fine dei tasti: caricamento, attesa e tasti piu' un margine
    durata = sum(float(t[6:]) if t.startswith('sleep:') else 0.45 for t in caso['tasti'])
    autosave = caso.get('autosave') or int(15 + caso.get('attesa_iniziale', 4) + durata + 10)
    open(cfg, 'w').write(CFG.format(saves=saves, dir=lavoro, gioco=gioco, autosave=autosave))
    binp = os.path.join(lavoro, 'scummvm')
    shutil.copy2(BINARI[binario], binp)
    vivo = os.path.join(lavoro, 'vivo.json')
    env = dict(os.environ, DISPLAY=DISPLAY, SDL_AUDIODRIVER='dummy', XDG_DATA_HOME=os.path.join(lavoro, 'xdg/data'),
               XDG_CACHE_HOME=os.path.join(lavoro, 'xdg/cache'), XDG_CONFIG_HOME=os.path.join(lavoro, 'xdg/config'),
               U6_LIVE_STATE=vivo, U6_TELEMETRIA=os.path.join(lavoro, 'telemetria'),
               U6_CONVERSAZIONI=os.path.join(lavoro, 'conversazioni'), U6_PREFERENZE=os.path.join(lavoro, 'telemetria'))
    proc = subprocess.Popen([binp, '-c', cfg, '--logfile=' + os.path.join(lavoro, 'log.txt'), '--save-slot=1', 'ultima6'],
                            env=env, stdout=open(os.path.join(lavoro, 'out.txt'), 'w'), stderr=subprocess.STDOUT)
    esito = {'caso': nome, 'binario': binario, 'sha1': sha1(BINARI[binario])[:12], 'volta': volta,
             'scenario': caso['scenario'], 'tasti': caso['tasti'], 'autosave_period': autosave}
    try:
        for _ in range(60):
            if os.path.exists(vivo):
                break
            time.sleep(0.5)
        time.sleep(caso.get('attesa_iniziale', 4))
        w = finestra()
        if not w or not os.path.exists(vivo):
            esito['errore'] = 'la partita non si e\' caricata'
            return esito
        esito['vivo_prima'] = json.load(open(vivo))
        shutil.copy2(vivo, os.path.join(dest, 'vivo_prima.json'))
        schermata(w, os.path.join(dest, '00_caricata.png'))
        tasti(w, caso['tasti'], dest, '')
        prima = time.time()            # un autosalvataggio fatto durante il dialogo non conta
        # l'autosalvataggio dopo i tasti (la conversazione deve essere finita: durante non si salva)
        fatto = None
        for _ in range(int((autosave + 20) / 0.5)):
            cand = [p for p in glob.glob(os.path.join(saves, '*')) if os.path.getmtime(p) > prima + 0.5]
            if cand:
                time.sleep(1.5)
                fatto = leggi_autosalvataggio(saves)
                break
            time.sleep(0.5)
        schermata(w, os.path.join(dest, '99_fine.png'))
        esito['vivo_dopo'] = json.load(open(vivo))
        shutil.copy2(vivo, os.path.join(dest, 'vivo_dopo.json'))
        if fatto:
            p, ol, inv = fatto
            esito['salvataggio'] = os.path.basename(p)
            esito['salvataggio_ms'] = salvataggi.leggi_scummvm(p)[2].get('durata_ms')
            esito['karma_salvato'] = ol[banco.O_KARMA]
            esito['inventari'] = {str(a): inv.get(a, []) for a in caso.get('attori', [])}
            esito['flag_salvati'] = {str(a): ol[banco.O_FLAG + a] for a in caso.get('attori', [])}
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
        for sub in ('telemetria', 'conversazioni'):
            for f in glob.glob(os.path.join(lavoro, sub, '**', '*'), recursive=True):
                if os.path.isfile(f) and not f.endswith('preferenze'):
                    rel = os.path.relpath(f, lavoro).replace('/', '__')
                    shutil.copy2(f, os.path.join(dest, rel))
        for f in ('log.txt', 'out.txt'):
            if os.path.exists(os.path.join(lavoro, f)):
                shutil.copy2(os.path.join(lavoro, f), os.path.join(dest, f))
        if not tieni:
            shutil.rmtree(lavoro, ignore_errors=True)
    esito['eventi'] = eventi(dest)
    json.dump(esito, open(os.path.join(dest, 'esito.json'), 'w'), indent=1, ensure_ascii=False)
    return esito


def eventi(dest):
    """Le righe del registro degli eventi copiate in dest (JSON per riga), senza l'ora."""
    out = []
    for f in sorted(glob.glob(os.path.join(dest, 'telemetria__*'))):
        for riga in open(f, encoding='utf-8', errors='replace'):
            riga = riga.strip()
            if not riga.startswith('{'):
                continue
            try:
                e = json.loads(riga)
            except ValueError:
                continue
            out.append(e)
    return out


def oggetti(vivo, attore=None, obj=None):
    return [o for o in vivo.get('inventario', []) if (attore is None or o[3] == attore) and (obj is None or o[0] == obj)]


def riassunto(e):
    """Una riga: karma, flag, gli oggetti che interessano, prima e dopo."""
    if 'errore' in e:
        return '%s %s: ERRORE %s' % (e['caso'], e['binario'], e['errore'])
    vp, vd = e['vivo_prima'], e['vivo_dopo']
    t = '%s [%s %s] karma %s->%s' % (e['caso'], e['binario'], e['sha1'], vp.get('karma'), vd.get('karma'))
    return t


def conversazioni(dest):
    """Le righe dette nei dialoghi (dalle conversazioni registrate da ScummVM), in ordine."""
    out = []
    for f in sorted(glob.glob(os.path.join(dest, 'conversazioni__*'))):
        try:
            d = json.load(open(f, encoding='utf-8'))
        except ValueError:
            continue
        for r in d.get('righe', []):
            out.append('%s: %s' % (r.get('chi'), r.get('testo')))
    return out


def differenze(prima, dopo):
    """Gli oggetti della compagnia (vivo.json) che cambiano: [(obj, qualita', quantita', attore), +/-n]."""
    from collections import Counter
    def conta(v):
        c = Counter()
        for o in v.get('inventario', []):
            c[(o[0], o[1] if o[0] not in banco.IMPILABILI else 0, o[3])] += o[2] if o[0] in banco.IMPILABILI else 1
        return c
    a, b = conta(prima), conta(dopo)
    return sorted((k, b[k] - a[k]) for k in set(a) | set(b) if a[k] != b[k])


def mostra(etichetta):
    dest = os.path.join(ESITI, etichetta)
    e = json.load(open(os.path.join(dest, 'esito.json'), encoding='utf-8'))
    print('==', etichetta, e.get('sha1'), e.get('errore', ''), e.get('errore_salvataggio', ''))
    for r in conversazioni(dest):
        print('   ', r[:160])
    if 'vivo_prima' in e:
        print('  karma (vivo.json)', e['vivo_prima'].get('karma'), '->', e['vivo_dopo'].get('karma'))
        print('  compagnia, oggetti cambiati [(obj, qualita\', attore), n]:', differenze(e['vivo_prima'], e['vivo_dopo']))
    for ev in e.get('eventi', []):
        if ev.get('t') in ('scambio', 'karma'):
            print('  evento', {k: v for k, v in ev.items() if k not in ('s', 'n', 'ms', 'gm', 'x', 'y', 'z', 'r')})
    if 'inventari' in e:
        print('  salvataggio: karma', e.get('karma_salvato'), 'flag', e.get('flag_salvati'))
        for a, inv in e['inventari'].items():
            print('   attore', a, [tuple(o[:3]) for o in inv if o[0] not in (43, 27, 22, 12, 3, 188, 89, 117, 120, 129)])


INTERESSANTI = (64, 151, 152, 58, 57, 265, 139, 417, 77, 128, 88, 66, 69, 70, 71, 72)
TEMPO = ('s', 'n', 'ms', 'gm', 'testata', 'sec')
# righe che non vengono dal dialogo e cambiano da una volta all'altra: le schiuse a caso delle uova vicine
# (comparsa) e l'autosalvataggio, che cade quando cade
FUORI = ('comparsa', 'salvataggio')


def eventi_normalizzati(e):
    """Il registro degli eventi senza i campi del tempo e della sessione (ms, gm, s, n, sec), senza la riga di testata e
    senza le righe FUORI."""
    return [{k: v for k, v in ev.items() if k not in TEMPO} for ev in e.get('eventi', [])
            if 'testata' not in ev and ev.get('t') not in FUORI]


def tabella(nomi, out):
    """Il confronto prima/dopo di ogni caso: righe dette, oggetti cambiati nella compagnia, oggetti dei PNG nel
    salvataggio, karma e flag; per i casi senza qualita' anche il registro degli eventi, campo per campo."""
    casi = json.load(open(os.path.join(QUI, 'casi_fentrissa.json'), encoding='utf-8'))
    for c in casi:
        if nomi and c['nome'] not in nomi:
            continue
        out.append('## %s: %s' % (c['nome'], c.get('descrizione', '')))
        out.append('   scenario %s' % c['scenario'])
        per_bin = {}
        for d in sorted(glob.glob(os.path.join(ESITI, c['nome'] + '_*_[0-9]'))):
            et = os.path.basename(d)
            if not et[len(c['nome']):].count('_') == 2:
                continue
            e = json.load(open(os.path.join(d, 'esito.json'), encoding='utf-8'))
            per_bin.setdefault(e['binario'], []).append(e)
            out.append('### %s (binario %s, %s)' % (et, e['binario'], e['sha1']))
            if 'errore' in e:
                out.append('   ERRORE: %s' % e['errore'])
                continue
            for r in conversazioni(d):
                out.append('   | ' + r)
            out.append('   karma %s -> %s; oggetti della compagnia cambiati: %s' % (
                e['vivo_prima'].get('karma'), e['vivo_dopo'].get('karma'),
                ', '.join('%d/%d di %d: %+d' % (k[0], k[1], k[2], n) for k, n in differenze(e['vivo_prima'], e['vivo_dopo']))
                or 'nessuno'))
            if 'inventari' in e:
                for a, inv in e['inventari'].items():
                    out.append('   nel salvataggio, attore %s: %s; flag 0x%02x' % (
                        a, ' '.join('%d/%d%s' % (o[0], o[1], ' x%d' % o[2] if o[0] in banco.IMPILABILI else '')
                                    for o in inv if o[0] in INTERESSANTI) or '-', e['flag_salvati'][a]))
                out.append('   karma nel salvataggio %s' % e.get('karma_salvato'))
            else:
                out.append('   ' + e.get('errore_salvataggio', ''))
            for ev in e.get('eventi', []):
                if ev.get('t') in ('scambio', 'karma'):
                    out.append('   evento ' + json.dumps({k: v for k, v in ev.items() if k not in TEMPO + ('x', 'y', 'z', 'r')},
                                                         ensure_ascii=False))
        if 'prima' in per_bin and 'dopo' in per_bin and c.get('senza_qualita'):
            a, b = eventi_normalizzati(per_bin['prima'][0]), eventi_normalizzati(per_bin['dopo'][0])
            out.append('   REGISTRO DEGLI EVENTI prima/dopo: %s (%d e %d righe; tolti i campi del tempo e della sessione, le '
                       'schiuse a caso delle uova e l\'autosalvataggio)'
                       % ('IDENTICO' if a == b else 'DIVERSO', len(a), len(b)))
            if a != b:
                for x, y in zip(a, b):
                    if x != y:
                        out.append('     prima %s\n     dopo  %s' % (x, y))
        out.append('')


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=('elenco', 'prova', 'tutti', 'mostra', 'tabella'))
    ap.add_argument('casi', nargs='*')
    ap.add_argument('--binari', default='nuovo')
    ap.add_argument('--volte', type=int, default=1)
    ap.add_argument('--tieni', action='store_true')
    a = ap.parse_args(argv)
    casi = json.load(open(os.path.join(QUI, 'casi_fentrissa.json'), encoding='utf-8'))
    if a.cmd == 'tabella':
        out = []
        tabella(a.casi, out)
        print('\n'.join(out))
        return 0
    if a.cmd == 'mostra':
        for x in a.casi:
            for d in sorted(glob.glob(os.path.join(ESITI, x + '*'))):
                mostra(os.path.basename(d))
        return 0
    if a.cmd == 'elenco':
        for c in casi:
            print('%-28s %s' % (c['nome'], c.get('descrizione', '')))
        return 0
    scelti = [c for c in casi if not c.get('a_mano')] if a.cmd == 'tutti' else [c for c in casi if c['nome'] in a.casi]
    if any(c.get('a_mano') for c in scelti):
        raise SystemExit('questi casi si fanno a mano, con mano.py: %s' % [c['nome'] for c in scelti if c.get('a_mano')])
    if a.cmd == 'prova' and len(scelti) != len(a.casi):
        raise SystemExit('casi sconosciuti: %s' % (set(a.casi) - {c['nome'] for c in scelti}))
    os.makedirs(ESITI, exist_ok=True)
    pid_x = xvfb()
    try:
        for c in scelti:
            for b in a.binari.split(','):
                for v in range(1, a.volte + 1):
                    e = caso_corre(c, b, v, a.tieni)
                    print(riassunto(e), flush=True)
    finally:
        if pid_x:
            os.kill(pid_x, signal.SIGTERM)
    return 0


if __name__ == '__main__':
    sys.exit(main())
