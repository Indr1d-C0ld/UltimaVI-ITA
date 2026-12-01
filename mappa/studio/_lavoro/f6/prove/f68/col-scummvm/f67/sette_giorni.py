#!/usr/bin/env python3
"""sette_giorni.py [--casi d:h,...] [--solo-attesi]: il collaudo dei sette giorni della D40 (F6.7, lavoro motore 1) nella
[collaudo ScummVM F6.8, 15/10/2026: copia di f67/col-scummvm/sette_giorni.py con scratch .../f68/col-scummvm/f67 e display :82]
ScummVM di scummvm-it.

Per ogni giorno della settimana d (1-7) e ogni ora h fra 0, 12, 19 e 20: un salvataggio del banco
(../../banco/banco.py) alle h-1:58 del giorno 7+d di luglio (giorno della settimana d; per h = 0 le 23:58 del giorno
prima, cosi' passa anche la mezzanotte), coi sette PNG con voci legate al giorno (Thindle 100, gli zingari 133-137,
Mandrake 180) al posto e col lavoro della voce in vigore a quell'ora secondo la regola dell'originale, e la compagnia nella
sala del trono, lontana da tutti. ScummVM (svm.sh, slot «Salvataggio Originale») con la copia di ultima.dat che scrive
la traccia (dat_traccia.py); quattro turni con la barra spaziatrice; poi traccia.py.
Si controlla:
- al caricamento (la riga delle h-1:59): ognuno e' ancora dove l'ha messo il banco, cioe' la ricostruzione del motore
  da' la stessa voce dell'originale (getScheduleDayPos, chiamata da ActorManager::load);
- dopo il cambio d'ora (la riga delle h:02): ognuno e' alla voce in vigore alle h del giorno d con la regola dell'originale
  (lontano dalla compagnia e con la meta fuori vista, ci va di colpo).
Accanto, la voce che avrebbe dato la regola di prima (l'ultima voce dell'ora, senza il giorno), per contare i casi in
cui le due regole differiscono. Esito in sette_giorni.txt (o sullo stdout con --solo-attesi, senza giocare).
Per il confronto col motore di prima: DATI_TRACCIA=cartella (dat_traccia.py con DAT_SORGENTE) e USCITA=file."""
import json
import os
import subprocess
import sys
import time

QUI = os.path.dirname(os.path.abspath(__file__))
U6 = '/data/claude/ultima6'
S = '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f68/col-scummvm/f67'
DATI_TRACCIA = os.environ.get('DATI_TRACCIA') or os.path.join(S, 'dati_traccia')  # o la copia di prima, per il confronto
PNG = [100, 133, 134, 135, 136, 137, 180]
ORE = [0, 12, 19, 20]

pers = json.load(open(os.path.join(U6, 'mappa/web/dati/personaggi.json')))
pers = pers if isinstance(pers, list) else pers.get('personaggi', pers)
if isinstance(pers, dict):
    pers = list(pers.values())
AGENDA = {p['id']: p['agenda'] for p in pers if p.get('id') in PNG}
NOME = {p['id']: p['nome'] for p in pers if p.get('id') in PNG}


def sett(giorno):
    return giorno % 7 or 7


def voce_dos(a, ora, settimana):
    """la voce in vigore alle ora del giorno della settimana: indietro ora per ora (al piu' una settimana), la prima
    ora con voci di giorno 0 o di quel giorno, l'ultima di quelle nell'ordine del file"""
    voci = AGENDA[a]
    h, g = ora, settimana
    for _ in range(7 * 24):
        t = [i for i, v in enumerate(voci) if v[0] == h and v[1] in (0, g)]
        if t:
            return t[-1]
        h -= 1
        if h < 0:
            h, g = 23, (7 if g == 1 else g - 1)
    return None


def voce_vecchia(a, ora):
    """la regola di prima (Actor::getSchedulePos di Nuvie): l'ultima voce che comincia entro l'ora; prima della
    prima, l'ultima"""
    voci = AGENDA[a]
    scelta = len(voci) - 1
    for i, v in enumerate(voci):
        if v[0] <= ora:
            scelta = i
    return scelta


def casi():
    for d in range(1, 8):
        for h in ORE:
            yield d, h


def momento(d, h):
    """(giorno del mese, ora, minuto) della partenza: le h-1:58 del giorno 7+d, per h = 0 le 23:58 del giorno 6+d"""
    if h == 0:
        return 6 + d, 23, 58
    return 7 + d, h - 1, 58


def attesi(d, h):
    g0, h0, _ = momento(d, h)
    prima = {a: voce_dos(a, h0, sett(g0)) for a in PNG}
    dopo = {a: voce_dos(a, h, d) for a in PNG}
    vecchia = {a: voce_vecchia(a, h) for a in PNG}
    return prima, dopo, vecchia


def pos(a, i):
    v = AGENDA[a][i]
    return (v[3], v[4], v[5])


def svm(*args, env=None):
    e = dict(os.environ)
    if env:
        e.update(env)
    return subprocess.run([os.path.join(QUI, 'svm.sh')] + list(args), env=e, capture_output=True, text=True)


def leggi_traccia(nome):
    r = subprocess.run([sys.executable, os.path.join(QUI, 'traccia.py'),
                        os.path.join(S, 'sito_%s/privato/telemetria' % nome)] + [str(a) for a in PNG],
                       capture_output=True, text=True)
    righe = {}
    for line in r.stdout.splitlines():
        p = line.split()
        g, o = int(p[0]), p[1]
        att = {}
        for x in p[2:]:
            n, c = x.split(':')
            xx, yy, zz, w = c.split(',')
            att[int(n)] = (int(xx), int(yy), int(zz), int(w, 16))
        righe[(g, o)] = att
    return righe


def gioca(d, h):
    nome = 'g%d_%02d' % (d, h)
    g0, h0, m0 = momento(d, h)
    sc = {'descrizione': 'F6.7, sette giorni: giorno %d (settimana %d) alle %02d:%02d, i sette PNG al posto della voce in vigore'
                         % (g0, sett(g0), h0, m0),
          'ora': '%02d:%02d' % (h0, m0), 'giorno': g0, 'mese': 7,
          'png': [{'attore': a} for a in PNG]}
    os.makedirs(os.path.join(S, 'scenari'), exist_ok=True)
    f = os.path.join(S, 'scenari', nome + '.json')
    json.dump(sc, open(f, 'w'), ensure_ascii=False, indent=1)
    r = svm('prepara', nome, f)
    if r.returncode:
        return None, 'prepara: ' + r.stdout[-400:] + r.stderr[-400:]
    svm('avvia', nome, env={'DATI': DATI_TRACCIA})
    time.sleep(7)
    for _ in range(5):
        svm('k', 'space')
    time.sleep(2.5)
    svm('ferma', nome)
    return leggi_traccia(nome), None


def main():
    solo = '--solo-attesi' in sys.argv
    scelti = None
    if '--casi' in sys.argv:
        scelti = {tuple(int(x) for x in c.split(':')) for c in sys.argv[sys.argv.index('--casi') + 1].split(',')}
    out = []
    tot = ok = diversi_vecchia = 0
    for d, h in casi():
        if scelti and (d, h) not in scelti:
            continue
        prima, dopo, vecchia = attesi(d, h)
        g0, h0, m0 = momento(d, h)
        out.append('== settimana %d, ore %d (partenza %d luglio %02d:%02d, settimana %d)' % (d, h, g0, h0, m0, sett(g0)))
        tr, err = (None, None) if solo else gioca(d, h)
        if err:
            out.append('   ERRORE ' + err)
            continue
        for a in PNG:
            p0, p1 = pos(a, prima[a]), pos(a, dopo[a])
            riga = '   %3d %-9s originale: prima voce %d %s, dopo voce %d %s%s' % (
                a, NOME[a], prima[a], AGENDA[a][prima[a]][:2], dopo[a], AGENDA[a][dopo[a]][:2],
                ' (cambia)' if dopo[a] != prima[a] else '')
            if vecchia[a] != dopo[a]:
                riga += '; regola di prima: voce %d %s' % (vecchia[a], AGENDA[a][vecchia[a]][:2])
                diversi_vecchia += 1
            if tr is not None:
                carico = tr.get((g0, '%02d:%02d' % (h0, m0 + 1)))
                fine = tr.get((d + 7, '%02d:02' % h))
                c = carico[a][:3] if carico else None
                fn = fine[a][:3] if fine else None
                e1 = c == p0
                e2 = fn == p1
                tot += 1
                ok += e1 and e2
                riga += '\n         ScummVM: al caricamento %s %s, alle %02d:02 %s %s' % (
                    c, 'OK' if e1 else 'ATTESO %s' % (p0,), h, fn, 'OK' if e2 else 'ATTESO %s' % (p1,))
            out.append(riga)
    out.append('')
    if not solo:
        out.append('ESITO: %d PNG-casi su %d come la regola dell'originale (al caricamento e dopo il cambio d\'ora)' % (ok, tot))
    out.append('voci in cui la regola di prima di ScummVM dava un\'altra voce: %d' % diversi_vecchia)
    testo = '\n'.join(out) + '\n'
    if solo:
        print(testo)
    else:
        open(os.path.join(QUI, os.environ.get('USCITA') or 'sette_giorni.txt'), 'w').write(testo)
        print(testo[-600:])


if __name__ == '__main__':
    main()
