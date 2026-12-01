#!/usr/bin/env python3
"""Collaudo ScummVM della F6.5 (consegne, resurrezione pagata, qualita' degli oggetti nei dialoghi), 9/10/2026.

Per ogni caso di casi.json: lo scenario del banco (f6/prove/banco/banco.py; con «annida» la borsa nella borsa di
f6/prove/f65/dialoghi-a/prepara_f65a.py) in una copia usa e getta della BUILD DI PROVA (tools/u6it.py build --out in
SCRATCH/build, dai listati di mod/converse e da traduzione/dialoghi.po di oggi); una COPIA del binario scummvm-it
(SCRATCH/scummvm); un SITO DI PROVA INTERO per la partita (mappa/web copiata, tessere collegate, privato/ vuota) col
cronista vero (--sito sulla copia) acceso prima di ScummVM e spento (SIGTERM, l'ultimo giro) dopo. vivo.json, registro
degli eventi, conversazioni e preferenze vanno nel privato/ del sito di prova, come con gioca.sh. La partita si carica
dallo slot «Salvataggio Originale» (--save-slot=1). Display :82 (Xvfb mio, gia' acceso). Dopo i tasti ScummVM scrive da
se' l'autosalvataggio (autosave_period oltre la fine dei tasti): li' karma, flag e gli inventari dei personaggi.

Esiti in esiti/NOME/: esito.json, vivo_prima/dopo.json, eventi.txt (la tabella telemetria del cronista: tutti gli eventi,
anche quelli che la copia continua dei SEG perderebbe), conversazioni.txt, cronaca.txt (diario, passi, traguardi,
conteggi di karma, oro e oggetti), schermate.

    python3 col65.py elenco
    python3 col65.py prova CASO [CASO...]
    python3 col65.py mostra CASO [CASO...]
"""
import argparse
import glob
import hashlib
import json
import os
import shutil
import signal
import sqlite3
import subprocess
import sys
import tempfile
import time
from collections import Counter

QUI = os.path.dirname(os.path.abspath(__file__))
PROGETTO = '/data/claude/ultima6'
PROVE = os.path.join(PROGETTO, 'mappa/studio/_lavoro/f6/prove')
BANCO = os.path.join(PROVE, 'banco')
sys.path.insert(0, BANCO)
sys.path.insert(0, os.path.join(PROGETTO, 'mappa'))
sys.path.insert(0, os.path.join(PROVE, 'f65/dialoghi-a'))
import banco  # noqa: E402
import salvataggi  # noqa: E402
import prepara_f65a  # noqa: E402

SCRATCH = os.environ.get('COL_SCRATCH',
                         '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f65/col-scummvm')
DISPLAY = os.environ.get('COL_DISPLAY', ':82')
BUILD = os.path.join(SCRATCH, 'build')
BINARIO = os.path.join(SCRATCH, 'scummvm')
ESITI = os.path.join(QUI, 'esiti')
WEB = os.path.join(PROGETTO, 'mappa/web')
ENV = dict(os.environ, DISPLAY=DISPLAY)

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
description=Ultima VI collaudo F6.5
engineid=ultima
gameid=ultima6
path={gioco}
extrapath=/data/claude/ultima6/scummvm-it/dati
guioptions=lang_Italian
skip_intro=true
"""


def sha1(p):
    return hashlib.sha1(open(p, 'rb').read()).hexdigest()


def finestra():
    for _ in range(60):
        r = subprocess.run(['xdotool', 'search', '--class', 'scummvm'], env=ENV, capture_output=True, text=True)
        w = [x for x in r.stdout.split() if x.strip()]
        if w:
            return w[-1]
        time.sleep(0.5)
    return None


def schermata(w, dest):
    g = subprocess.run(['xdotool', 'getwindowgeometry', '--shell', w], env=ENV, capture_output=True, text=True).stdout
    d = dict(x.split('=') for x in g.split() if '=' in x)
    crop = '%sx%s+%s+%s' % (d.get('WIDTH', 640), d.get('HEIGHT', 480), d.get('X', 0), d.get('Y', 0))
    subprocess.run(['import', '-window', 'root', '-crop', crop, '+repage', dest], env=ENV, capture_output=True)


def dialogo(vivo):
    try:
        return json.load(open(vivo)).get('dialogo', 0)
    except (OSError, ValueError):
        return None


def tasti(w, seq, cartella, vivo, log):
    """sleep:N, type:TESTO, avanti:N (N spazi, poi N cancellazioni: le attese che ci sono passano, quelle in piu' si
    cancellano alla domanda), shot:NOME, congedo (Return finche' il vivo.json dice il colloquio aperto, al piu' 12),
    attendi_dialogo (finche' il colloquio non e' aperto, al piu' 10 s), o un tasto di xdotool."""
    subprocess.run(['xdotool', 'windowfocus', '--sync', w], env=ENV, capture_output=True)
    for t in seq:
        log.append(t)
        if t.startswith('sleep:'):
            time.sleep(float(t[6:]))
        elif t.startswith('type:'):
            subprocess.run(['xdotool', 'type', '--delay', '120', '--window', w, t[5:]], env=ENV)
            time.sleep(0.3)
        elif t.startswith('avanti:'):
            n = int(t[7:])
            tasti(w, ['space', 'sleep:0.6'] * n + ['BackSpace'] * n, cartella, vivo, [])
        elif t.startswith('shot:'):
            schermata(w, os.path.join(cartella, '%s.png' % t[5:]))
        elif t == 'congedo':
            for i in range(12):
                d = dialogo(vivo)
                if d == 0:
                    break
                tasti(w, ['Return', 'sleep:2.5'], cartella, vivo, [])
            log.append('  (dialogo alla fine del congedo: %s)' % dialogo(vivo))
        elif t == 'attendi_dialogo':
            for _ in range(20):
                if dialogo(vivo):
                    break
                time.sleep(0.5)
            log.append('  (dialogo: %s)' % dialogo(vivo))
        else:
            subprocess.run(['xdotool', 'keydown', '--window', w, t], env=ENV)
            time.sleep(0.08)
            subprocess.run(['xdotool', 'keyup', '--window', w, t], env=ENV)
            time.sleep(0.35)


def inventari(blocco):
    """{attore: [(obj, qualita', quantita', dentro)]} dal blocco degli inventari di un salvataggio di Nuvie (come
    f6/prove/f65/motore/svm.py)."""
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
    """Gli oggetti della compagnia (vivo.json) che cambiano: [((obj, qualita', attore), +/-n)]."""
    def conta(v):
        c = Counter()
        for o in v.get('inventario', []):
            c[(o[0], o[1] if o[0] not in banco.IMPILABILI else 0, o[3])] += o[2] if o[0] in banco.IMPILABILI else 1
        return c
    a, b = conta(prima), conta(dopo)
    return sorted((k, b[k] - a[k]) for k in set(a) | set(b) if a[k] != b[k])


def sito_di_prova(dest):
    os.makedirs(dest)
    for f in os.listdir(WEB):
        if f in ('tessere', 'privato'):
            continue
        s = os.path.join(WEB, f)
        if os.path.isdir(s):
            shutil.copytree(s, os.path.join(dest, f), symlinks=True)
        else:
            shutil.copy2(s, os.path.join(dest, f))
    os.symlink(os.path.join(WEB, 'tessere'), os.path.join(dest, 'tessere'))
    for d in ('telemetria', 'conversazioni', 'appunti'):
        os.makedirs(os.path.join(dest, 'privato', d))
    if os.path.exists(os.path.join(WEB, 'privato', '.htaccess')):
        shutil.copy2(os.path.join(WEB, 'privato', '.htaccess'), os.path.join(dest, 'privato'))


def scenario_percorso(sc):
    if os.path.isabs(sc):
        return sc
    if '/' in sc:
        return os.path.join(PROVE, sc)
    return os.path.join(BANCO, 'scenari', sc + '.json')


def estrai(sito, dest):
    """Dal cronaca.sqlite del sito di prova (sola lettura): eventi del registro, conversazioni, diario, passi,
    traguardi, conteggi."""
    p = os.path.join(sito, 'privato', 'cronaca.sqlite')
    out = {}
    if not os.path.exists(p):
        return {'errore': 'nessun cronaca.sqlite'}
    db = sqlite3.connect('file:%s?mode=ro' % p, uri=True)
    ev = []
    for n, tipo, dati, part in db.execute(
            "SELECT n, tipo, dati, partita FROM telemetria WHERE tipo != 'comparsa' ORDER BY s, n"):
        ev.append([n, tipo, json.loads(dati), part])
    out['eventi'] = ev
    conv = []
    for npc, righe in db.execute('SELECT npc, righe FROM conversazioni ORDER BY id'):
        conv.append({'npc': npc, 'righe': json.loads(righe)})
    out['conversazioni'] = conv
    out['partite'] = [list(r) for r in db.execute('SELECT id, avatar, motore, unita_in FROM partite ORDER BY id')]
    out['diario'] = [list(r) for r in db.execute('SELECT partita, gioco, tipo, testo, rif FROM eventi ORDER BY id')]
    out['passi'] = [list(r) for r in db.execute('SELECT partita, quest, passo, gioco FROM passi ORDER BY partita, quest, passo')]
    out['traguardi'] = [list(r) for r in db.execute('SELECT partita, traguardo, gioco FROM traguardi ORDER BY partita, traguardo')]
    out['memoria'] = [list(r) for r in db.execute("SELECT partita, chiave, valore FROM memoria WHERE chiave IN "
                                                   "('reazioni','senza_riga','oggetti') ORDER BY partita, chiave")]
    try:
        out['conteggi'] = [list(r) for r in db.execute(
            "SELECT partita, metrica, k1, k2, n, somma FROM conteggi WHERE ambito='partita' AND lettura='storia' AND "
            "metrica IN ('karma','oro_speso','oro_ricevuto','scambi','oggetti_dati','oggetti_ricevuti','acquisti',"
            "'vendite','resurrezioni','morti') ORDER BY metrica, k1, k2")]
    except sqlite3.Error as e:
        out['conteggi'] = 'errore %s' % e
    db.close()
    return out


def scrivi_testi(esito, dest):
    ex = esito.get('cronista', {})
    with open(os.path.join(dest, 'eventi.txt'), 'w') as f:
        for n, tipo, dati, part in ex.get('eventi', []):
            f.write('%s %s %s p%s\n' % (n, tipo, json.dumps(dati, ensure_ascii=False), part))
    with open(os.path.join(dest, 'conversazioni.txt'), 'w') as f:
        for c in ex.get('conversazioni', []):
            f.write('== npc %s\n' % c['npc'])
            for r in c['righe']:
                f.write('  %-9s %s\n' % (r.get('chi'), r.get('testo')))
    with open(os.path.join(dest, 'cronaca.txt'), 'w') as f:
        f.write('partite %s\n' % ex.get('partite'))
        for r in ex.get('diario', []):
            if 'prima del diario' not in (r[3] or ''):
                f.write('  diario %s\n' % r)
        f.write('  passi:\n')
        for r in ex.get('passi', []):
            f.write('    %s\n' % r)
        f.write('  traguardi: %s\n' % [r[1] for r in ex.get('traguardi', [])])
        f.write('  memoria: %s\n' % ex.get('memoria'))
        f.write('  conteggi:\n')
        for r in ex.get('conteggi', []) if isinstance(ex.get('conteggi'), list) else [ex.get('conteggi')]:
            f.write('    %s\n' % (r,))


def corre(caso):
    nome = caso['nome']
    dest = os.path.join(ESITI, nome)
    if os.path.exists(dest):
        shutil.rmtree(dest)
    os.makedirs(dest)
    lavoro = os.path.join(SCRATCH, 'run', nome)
    if os.path.exists(lavoro):
        shutil.rmtree(lavoro)
    os.makedirs(lavoro)
    sc = scenario_percorso(caso['scenario'])
    if caso.get('base_scenario'):
        # due passi: lo scenario di base in lavoro/base, poi questo scenario sopra (chiave «base» del banco)
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            prepara_f65a.main([scenario_percorso(caso['base_scenario']), os.path.join(lavoro, 'base')])
        d = json.load(open(sc, encoding='utf-8'))
        d['base'] = os.path.join(lavoro, 'base', 'SAVEGAME')
        sc = os.path.join(lavoro, 'scenario.json')
        json.dump(d, open(sc, 'w'), ensure_ascii=False)
    sg = os.path.join(lavoro, 'sg')
    pa = [sc, sg] + (['--annida', caso['annida']] if caso.get('annida') else [])
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        prepara_f65a.main(pa)
    open(os.path.join(dest, 'banco.txt'), 'w').write(buf.getvalue())
    gioco = os.path.join(lavoro, 'gioco')
    shutil.copytree(BUILD, gioco, ignore=shutil.ignore_patterns('SAVEGAME'))
    shutil.copytree(os.path.join(sg, 'SAVEGAME'), os.path.join(gioco, 'SAVEGAME'))
    sito = os.path.join(lavoro, 'sito')
    sito_di_prova(sito)
    W = os.path.join(sito, 'privato')
    saves = os.path.join(lavoro, 'saves')
    for d in ('saves', 'xdg/data', 'xdg/cache', 'xdg/config'):
        os.makedirs(os.path.join(lavoro, d), exist_ok=True)
    durata = sum(float(t[6:]) if t.startswith('sleep:') else (1.3 * int(t[7:]) if t.startswith('avanti:') else
                 (15 if t == 'congedo' else 0.45)) for t in caso['tasti'])
    autosave = caso.get('autosave') or int(15 + caso.get('attesa_iniziale', 5) + durata + 12)
    cfg = os.path.join(lavoro, 'cfg.ini')
    open(cfg, 'w').write(CFG.format(saves=saves, dir=lavoro, gioco=gioco, autosave=autosave))
    binp = os.path.join(lavoro, 'scummvm')
    shutil.copy2(BINARIO, binp)
    vivo = os.path.join(W, 'vivo.json')
    env = dict(ENV, SDL_AUDIODRIVER='dummy', XDG_DATA_HOME=os.path.join(lavoro, 'xdg/data'),
               XDG_CACHE_HOME=os.path.join(lavoro, 'xdg/cache'), XDG_CONFIG_HOME=os.path.join(lavoro, 'xdg/config'),
               U6_LIVE_STATE=vivo, U6_TELEMETRIA=os.path.join(W, 'telemetria'),
               U6_CONVERSAZIONI=os.path.join(W, 'conversazioni'), U6_PREFERENZE=os.path.join(W, 'telemetria'))
    cron = subprocess.Popen([sys.executable, os.path.join(PROGETTO, 'mappa/cronista.py'), '--sito', sito],
                            stdout=open(os.path.join(lavoro, 'cronista.log'), 'w'), stderr=subprocess.STDOUT)
    time.sleep(1)
    proc = subprocess.Popen([binp, '-c', cfg, '--logfile=' + os.path.join(lavoro, 'log.txt'), '--save-slot=1',
                             'ultima6'], env=env, stdout=open(os.path.join(lavoro, 'out.txt'), 'w'),
                            stderr=subprocess.STDOUT)
    esito = {'caso': nome, 'descrizione': caso.get('descrizione', ''), 'scenario': caso['scenario'],
             'binario_sha1': sha1(binp)[:12], 'converse_a': sha1(os.path.join(gioco, 'CONVERSE.A'))[:12],
             'converse_b': sha1(os.path.join(gioco, 'CONVERSE.B'))[:12], 'autosave_period': autosave,
             'pid_scummvm': proc.pid, 'pid_cronista': cron.pid}
    log = []
    try:
        for _ in range(80):
            if os.path.exists(vivo):
                break
            time.sleep(0.5)
        time.sleep(caso.get('attesa_iniziale', 5))
        w = finestra()
        if not w or not os.path.exists(vivo):
            esito['errore'] = 'la partita non si e\' caricata'
            return esito
        vp = json.load(open(vivo))
        shutil.copy2(vivo, os.path.join(dest, 'vivo_prima.json'))
        schermata(w, os.path.join(dest, '00_caricata.png'))
        t0 = time.time()
        tasti(w, caso['tasti'], dest, vivo, log)
        esito['secondi_tasti'] = round(time.time() - t0, 1)
        prima = time.time()
        fatto = None
        if not caso.get('senza_autosalvataggio'):
            for _ in range(int((autosave + 25) / 0.5)):
                cand = []
                for p in glob.glob(os.path.join(saves, '*')):
                    try:          # il .tmp dell'autosalvataggio puo' sparire fra glob e stat
                        if not p.endswith('.tmp') and os.path.getmtime(p) > prima + 0.5 and os.path.getsize(p) > 1000:
                            cand.append(p)
                    except OSError:
                        pass
                if cand:
                    time.sleep(1.5)
                    fatto = max(cand, key=os.path.getmtime)
                    break
                time.sleep(0.5)
        time.sleep(1.5)
        schermata(w, os.path.join(dest, '99_fine.png'))
        vd = json.load(open(vivo))
        shutil.copy2(vivo, os.path.join(dest, 'vivo_dopo.json'))
        esito['karma'] = [vp.get('karma'), vd.get('karma')]
        esito['compagnia'] = [vp.get('compagnia'), vd.get('compagnia')]
        esito['dialogo_alla_fine'] = vd.get('dialogo')
        f = vd.get('flag', '')
        esito['flag_vivo'] = {a: f[2 * a:2 * a + 2] for a in caso.get('attori', [])}
        esito['compagnia_cambia'] = [[list(k), d] for k, d in differenze(vp, vd)]
        if fatto:
            ol, (inv,), _, _ = salvataggi.leggi_scummvm(fatto)
            iv = inventari(inv)
            esito['autosalvataggio'] = os.path.basename(fatto)
            esito['karma_salvato'] = ol[banco.O_KARMA]
            esito['flag_salvati'] = {a: '0x%02x' % ol[banco.O_FLAG + a] for a in caso.get('attori', [])}
            esito['inventari_salvati'] = {a: iv.get(a, []) for a in caso.get('attori', [])}
        elif not caso.get('senza_autosalvataggio'):
            esito['errore_salvataggio'] = 'nessun autosalvataggio dopo i tasti'
    finally:
        esito['tasti'] = log
        try:
            os.kill(proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            os.kill(proc.pid, signal.SIGKILL)
            proc.wait()
        time.sleep(4)               # l'ultimo segmento e l'ultima conversazione al cronista
        try:
            os.kill(cron.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            cron.wait(timeout=90)
        except subprocess.TimeoutExpired:
            os.kill(cron.pid, signal.SIGKILL)
            cron.wait()
        esito['cronista'] = estrai(sito, dest)
        esito['cronista_log'] = open(os.path.join(lavoro, 'cronista.log')).read()[-3000:]
        resti = os.listdir(os.path.join(W, 'telemetria')) + os.listdir(os.path.join(W, 'conversazioni'))
        esito['resti_non_assorbiti'] = [r for r in resti if r.startswith(('SEG-', 'CONV-'))]
        for fn in ('log.txt', 'out.txt'):
            if os.path.exists(os.path.join(lavoro, fn)):
                shutil.copy2(os.path.join(lavoro, fn), os.path.join(dest, fn))
        for fn in ('diario_gioco.txt',):
            if os.path.exists(os.path.join(W, fn)):
                shutil.copy2(os.path.join(W, fn), os.path.join(dest, fn))
        if caso.get('tieni_sito'):
            shutil.copytree(sito, os.path.join(SCRATCH, 'siti', nome), symlinks=True, dirs_exist_ok=True)
        json.dump(esito, open(os.path.join(dest, 'esito.json'), 'w'), indent=1, ensure_ascii=False)
        scrivi_testi(esito, dest)
        shutil.rmtree(lavoro, ignore_errors=True)
    return esito


INTERESSANTI = {64, 151, 152, 58, 417, 396, 394, 48, 81, 16, 405, 190, 88, 339, 241, 265, 77, 128, 66, 69, 70, 71, 72,
                65, 243, 244, 245, 246, 247, 248, 249, 250, 131}


def mostra(nome):
    dest = os.path.join(ESITI, nome)
    e = json.load(open(os.path.join(dest, 'esito.json'), encoding='utf-8'))
    print('==', nome, e.get('descrizione', ''))
    print('   binario', e.get('binario_sha1'), 'CONVERSE', e.get('converse_a'), e.get('converse_b'),
          e.get('errore', ''), e.get('errore_salvataggio', ''))
    ex = e.get('cronista', {})
    for c in ex.get('conversazioni', []):
        print('   -- conversazione npc', c['npc'])
        for r in c['righe']:
            print('      %s: %s' % (r.get('chi'), (r.get('testo') or '')[:200]))
    print('   karma vivo', e.get('karma'), 'salvato', e.get('karma_salvato'), '| compagnia', e.get('compagnia'),
          '| dialogo alla fine', e.get('dialogo_alla_fine'))
    print('   oggetti della compagnia cambiati:', e.get('compagnia_cambia'))
    print('   flag vivo', e.get('flag_vivo'), 'salvati', e.get('flag_salvati'))
    for a, inv in (e.get('inventari_salvati') or {}).items():
        print('   inventario salvato di', a, [tuple(o) for o in inv if o[0] in INTERESSANTI])
    for n, tipo, d, p in ex.get('eventi', []):
        if tipo in ('scambio', 'karma', 'resurrezione', 'morte', 'caricamento', 'salvataggio', 'uso'):
            print('   evento', n, tipo, json.dumps(d, ensure_ascii=False))
    print('   passi', [tuple(r[1:3]) for r in ex.get('passi', [])])
    print('   traguardi', [r[1] for r in ex.get('traguardi', [])])
    for r in ex.get('diario', []):
        if 'prima del diario' not in (r[3] or '') and r[2] not in ('sessione',):
            print('   diario', r[2], r[3][:160])
    cnt = ex.get('conteggi')
    if isinstance(cnt, list):
        for r in cnt:
            if r[1] != 'karma' or True:
                print('   conteggio', r[1:])
    if e.get('resti_non_assorbiti'):
        print('   RESTI NON ASSORBITI', e['resti_non_assorbiti'])
    if 'Traceback' in e.get('cronista_log', ''):
        print('   CRONISTA:', e['cronista_log'][-800:])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=('elenco', 'prova', 'mostra'))
    ap.add_argument('casi', nargs='*')
    a = ap.parse_args(argv)
    casi = json.load(open(os.path.join(QUI, 'casi.json'), encoding='utf-8'))
    if a.cmd == 'elenco':
        for c in casi:
            print('%-28s %s' % (c['nome'], c.get('descrizione', '')))
        return 0
    if a.cmd == 'mostra':
        for x in a.casi:
            mostra(x)
        return 0
    per_nome = {c['nome']: c for c in casi}
    sconosciuti = [x for x in a.casi if x not in per_nome]
    if sconosciuti:
        raise SystemExit('casi sconosciuti: %s' % sconosciuti)
    os.makedirs(ESITI, exist_ok=True)
    for x in a.casi:
        t = time.time()
        e = corre(per_nome[x])
        print('%s: %s karma %s errore %s %s (%.0f s)' % (x, e.get('binario_sha1'), e.get('karma'), e.get('errore', '-'),
                                                       e.get('errore_salvataggio', ''), time.time() - t), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
