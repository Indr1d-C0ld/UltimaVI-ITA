#!/usr/bin/env python3
"""Ripristino di un'istantanea di tools/backup.py in una cartella NUOVA (F6.9).

Non scrive mai sopra gli originali: la cartella di arrivo non deve esistere, e non puo' stare dentro il progetto,
dentro il sito, dentro le cartelle di ScummVM o dentro ~/backup-u6. I file si copiano davvero (non sono
collegamenti fisici all'istantanea: cambiarli non cambia il backup), poi si rileggono e si confrontano col
MANIFESTO.md5 dell'istantanea.

    python3 tools/backup_ripristina.py --elenca
    python3 tools/backup_ripristina.py --in /percorso/nuovo                    # l'ultima istantanea, tutta
    python3 tools/backup_ripristina.py --in /percorso/nuovo --istantanea 2026-10-15_044700 --solo progetto
    python3 tools/backup_ripristina.py --confronta /percorso/nuovo             # ripristino contro gli originali di oggi

Rimettere a posto e' un passo a mano, scritto in LEGGIMI-RIPRISTINO.txt nella cartella di arrivo: il progetto si
rifa' con «python3 tools/u6it.py build» (build/ul6) e «make» in scummvm-it (il binario), appunti/ torna di
www-data. Uscite: 0 bene, 1 differenze o errori, 2 argomenti o cartella di arrivo non ammessa.
"""
import argparse
import json
import os
import sqlite3
import stat
import subprocess
import sys
import time
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import backup  # noqa: E402

LEGGIMI = """Ripristino dell'istantanea {nome} (backup di {quando}), fatto il {oggi}.

Queste sono copie: niente e' stato rimesso al suo posto. Dove va ogni parte:

  progetto/            -> {progetto}
      Mancano apposta, perche' si rifanno:
        build/ul6                                   python3 tools/u6it.py build
        sito/ (tranne privato/, qui sotto)          mappa/pubblica.sh
        scummvm-it: binario, *.o, *.a, .deps       tools/compila_scummvm.sh
        __pycache__                                 da se'
      I collegamenti simbolici sono rimasti collegamenti, con il bersaglio di allora.
  privato/             -> {privato} (sito: cronaca.sqlite, stato dal vivo, schermate, ...)
      appunti/ era di www-data: qui i file sono di chi ha ripristinato, 0600. Rimessa al suo posto deve tornare
      scrivibile da Apache: cartella CHI_GIOCA:www-data 2770 (come la crea mappa/pubblica.sh) e file del gruppo
      www-data con scrittura per il gruppo (chmod 660), oppure di www-data (sudo chown). Proprietari e permessi di
      allora: ISTANTANEA.json, voce "non_fidati".
      appunti.sqlite fuori da appunti/ e' un resto di una versione vecchia del sito, che il codice di oggi non
      legge ne' scrive (mappa/web/api.php, DB_APPUNTI): non serve rimetterlo.
  scummvm-salvataggi/  -> ~/.local/share/scummvm
  scummvm-config/      -> ~/.config/scummvm

Contengono i file del gioco e i testi Origin: non vanno in un luogo pubblico ne' in un repository.
"""


def vietata(arrivo, dest_backup):
    """Il motivo per cui la cartella di arrivo non va bene, o None."""
    reale = os.path.realpath(arrivo)
    if os.path.lexists(arrivo):
        return '%s esiste gia\': il ripristino va sempre in una cartella nuova' % arrivo
    genitore = os.path.dirname(reale)
    if not os.path.isdir(genitore):
        return 'manca la cartella %s' % genitore
    protette = [s[1] for s in backup.SORGENTI] + [backup.SITO, dest_backup]
    for p in protette:
        p = os.path.realpath(p)
        if reale == p or reale.startswith(p.rstrip('/') + '/'):
            return '%s sta dentro %s: niente ripristini sopra o dentro gli originali o il backup' % (arrivo, p)
    return None


def ripristina(dest_backup, nome, arrivo, solo):
    snap = os.path.join(dest_backup, 'istantanee', nome)
    with open(os.path.join(snap, 'ISTANTANEA.json'), encoding='utf-8') as f:
        info = json.load(f)
    parti = [p for p in sorted(os.listdir(snap)) if os.path.isdir(os.path.join(snap, p))
             and not os.path.islink(os.path.join(snap, p))]
    if solo:
        sconosciute = set(solo) - set(parti)
        if sconosciute:
            print('parti che l\'istantanea non ha: %s (ha: %s)' % (', '.join(sorted(sconosciute)), ', '.join(parti)),
                  file=sys.stderr)
            return 2
        parti = [p for p in parti if p in solo]
    os.mkdir(arrivo, 0o700)
    for p in parti:
        # copia vera (niente --link-dest): il ripristino si puo' cambiare senza toccare il backup
        cmd = ['rsync', '-a', '-H', '--numeric-ids', os.path.join(snap, p) + '/', os.path.join(arrivo, p) + '/']
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode:
            print('ERRORE rsync di %s: %s' % (p, r.stderr.strip()), file=sys.stderr)
            return 1
    for n in ('ISTANTANEA.json', 'MANIFESTO.md5'):
        subprocess.run(['cp', '-p', os.path.join(snap, n), os.path.join(arrivo, n)], check=True)
    with open(os.path.join(arrivo, 'LEGGIMI-RIPRISTINO.txt'), 'w', encoding='utf-8') as f:
        f.write(LEGGIMI.format(progetto=backup.PROGETTO, privato=os.path.join(backup.SITO, 'privato'),
                               nome=nome, quando=info.get('inizio_leggibile', '?'),
                               oggi=time.strftime('%Y-%m-%d %H:%M')))
    # rilettura: ogni file del manifesto delle parti ripristinate, con il suo md5
    voci = backup.leggi_manifesto(os.path.join(snap, 'MANIFESTO.md5'))
    diff, contati = [], 0
    for rel, md5 in voci.items():
        if rel.split('/', 1)[0] not in parti:
            continue
        contati += 1
        try:
            fd = backup.apri_senza_link(arrivo, rel)
        except OSError as e:
            diff.append('%s: %s' % (rel, e.strerror))
            continue
        try:
            if backup.md5_fd(fd) != md5:
                diff.append('%s: md5 diverso dal manifesto' % rel)
        finally:
            os.close(fd)
    for d in diff:
        print('DIVERSO', d)
    print('ripristinata %s in %s (%s): %d file riletti contro il MANIFESTO.md5, %d differenze' % (
        nome, arrivo, ', '.join(parti), contati, len(diff)))
    print('leggere %s' % os.path.join(arrivo, 'LEGGIMI-RIPRISTINO.txt'))
    return 1 if diff else 0


def dump_sqlite(percorso):
    """Il contenuto di un database fidato (di chi gioca), per confrontare due copie che possono differire nei byte."""
    c = sqlite3.connect('file:%s?mode=ro' % urllib.parse.quote(percorso), uri=True)
    try:
        return '\n'.join(c.iterdump())
    finally:
        c.close()


def confronta(arrivo):
    """Il ripristino contro gli originali di oggi. Un file diverso o mancante e' un errore se l'originale non e'
    cambiato dopo l'inizio del backup; altrimenti e' solo «cambiato dopo»."""
    with open(os.path.join(arrivo, 'ISTANTANEA.json'), encoding='utf-8') as f:
        info = json.load(f)
    inizio = info['inizio']
    mio = os.getuid()
    totale = {'uguali': 0, 'cambiati dopo': 0, 'nuovi dopo': 0, 'esclusi': 0}
    errori = []
    for parte, orig in sorted(info['sorgenti'].items()):
        rip = os.path.join(arrivo, parte)
        if not os.path.isdir(rip):
            continue
        non_fidata = backup.NON_FIDATA.get(parte)
        visti = set()
        # 1) ogni voce del ripristino contro l'originale
        for cart, dirs, files in os.walk(rip):
            relc = os.path.relpath(cart, rip)
            relc = '' if relc == '.' else relc
            for n in sorted(files) + sorted(d for d in dirs if os.path.islink(os.path.join(cart, d))):
                rel = (relc + '/' + n).lstrip('/')
                visti.add(rel)
                pr = os.path.join(rip, rel)
                po = os.path.join(orig, rel)
                try:
                    so = os.lstat(po)
                except FileNotFoundError:
                    totale['cambiati dopo'] += 1     # tolto dopo il backup (non c'e' altro modo di non averlo)
                    continue
                sr = os.lstat(pr)
                dopo = max(so.st_mtime, so.st_ctime) >= inizio
                if stat.S_ISLNK(sr.st_mode):
                    uguale = stat.S_ISLNK(so.st_mode) and os.readlink(pr) == os.readlink(po)
                elif n.endswith('.sqlite') and so.st_uid == mio and stat.S_ISREG(so.st_mode) and not (
                        non_fidata and rel.split('/')[0] == non_fidata):
                    try:
                        uguale = dump_sqlite(pr) == dump_sqlite(po)
                    except sqlite3.Error as e:
                        uguale = backup.md5_file(pr) == backup.md5_file(po)
                else:
                    try:
                        fd = backup.apri_senza_link(orig, rel)
                    except OSError as e:
                        errori.append('%s/%s: l\'originale non si apre senza seguire collegamenti (%s)' % (
                            parte, rel, e.strerror))
                        continue
                    try:
                        uguale = stat.S_ISREG(so.st_mode) and backup.md5_fd(fd) == backup.md5_file(pr)
                    finally:
                        os.close(fd)
                if uguale:
                    totale['uguali'] += 1
                elif dopo:
                    totale['cambiati dopo'] += 1
                else:
                    errori.append('%s/%s: diverso dall\'originale, che non e\' cambiato dopo il backup' % (parte, rel))
            dirs[:] = [d for d in dirs if not os.path.islink(os.path.join(cart, d))]
        # 2) cio' che c'e' nell'originale e non nel ripristino: escluso apposta, nuovo, o perso
        for cart, dirs, files in os.walk(orig):
            relc = os.path.relpath(cart, orig)
            relc = '' if relc == '.' else relc
            tieni = []
            for d in dirs:
                rel = (relc + '/' + d).lstrip('/')
                if os.path.islink(os.path.join(cart, d)):
                    files.append(d)
                elif backup.escluso(parte, rel):
                    totale['esclusi'] += 1
                else:
                    tieni.append(d)
            dirs[:] = tieni
            for n in files:
                rel = (relc + '/' + n).lstrip('/')
                if rel in visti:
                    continue
                if backup.escluso(parte, rel):
                    totale['esclusi'] += 1
                    continue
                try:
                    so = os.lstat(os.path.join(orig, rel))
                except FileNotFoundError:
                    continue
                if max(so.st_mtime, so.st_ctime) >= inizio:
                    totale['nuovi dopo'] += 1
                elif non_fidata and rel.split('/')[0] == non_fidata and not stat.S_ISREG(so.st_mode):
                    totale['esclusi'] += 1          # collegamenti e file speciali di www-data: saltati apposta
                else:
                    errori.append('%s/%s: c\'e\' nell\'originale ma non nel ripristino' % (parte, rel))
    for e in errori:
        print('ERRORE', e)
    print('confronto con gli originali: %d uguali, %d cambiati dopo il backup, %d nuovi dopo il backup, '
          '%d esclusi apposta (si rifanno), %d errori' % (totale['uguali'], totale['cambiati dopo'],
                                                          totale['nuovi dopo'], totale['esclusi'], len(errori)))
    return 1 if errori else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--dest', default=os.environ.get('U6_BACKUP_DEST', backup.DEST_SERIE),
                    help='dove sono le istantanee (di serie ~/backup-u6)')
    ap.add_argument('--istantanea', default='ultima', help='il nome (AAAA-MM-GG_HHMMSS); di serie l\'ultima')
    ap.add_argument('--in', dest='arrivo', metavar='CARTELLA', help='la cartella NUOVA in cui ripristinare')
    ap.add_argument('--solo', action='append', default=[], metavar='PARTE',
                    help='solo questa parte (progetto, privato, scummvm-salvataggi, scummvm-config); ripetibile')
    ap.add_argument('--elenca', action='store_true')
    ap.add_argument('--confronta', metavar='CARTELLA', help='confronta un ripristino con gli originali di oggi')
    args = ap.parse_args()
    dest = os.path.abspath(os.path.expanduser(args.dest))
    fatte = backup.istantanee(dest)
    if args.elenca:
        for n in fatte:
            print(n)
        return 0
    if args.confronta:
        return confronta(os.path.abspath(args.confronta))
    if not args.arrivo:
        ap.error('serve --in CARTELLA (nuova), --elenca o --confronta')
    if not fatte:
        print('nessuna istantanea in %s' % dest, file=sys.stderr)
        return 1
    nome = fatte[-1] if args.istantanea == 'ultima' else args.istantanea
    if nome not in fatte:
        print('istantanea sconosciuta: %s (ci sono: %s)' % (nome, ', '.join(fatte)), file=sys.stderr)
        return 2
    arrivo = os.path.abspath(os.path.expanduser(args.arrivo))
    motivo = vietata(arrivo, dest)
    if motivo:
        print('NO: %s' % motivo, file=sys.stderr)
        return 2
    return ripristina(dest, nome, arrivo, args.solo)


if __name__ == '__main__':
    sys.exit(main())
