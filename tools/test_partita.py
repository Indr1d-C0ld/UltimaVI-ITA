#!/usr/bin/env python3
"""Prove di tools/partita.py su siti e salvataggi finti, in una cartella usa e getta: niente di vero si tocca (ne' il
sito, ne' copie/, ne' la configurazione di ScummVM). Esce con 0 solo se tutto torna."""
import contextlib
import fcntl
import hashlib
import io
import json
import os
import shutil
import sqlite3
import sys
import tarfile
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import partita as P      # noqa: E402

PNG = b'\x89PNG\r\n\x1a\n' + b'x' * 40
esiti = []


def prova(cosa, ok, dettaglio=''):
    esiti.append(bool(ok))
    print('%s %s%s' % ('ok  ' if ok else 'MALE', cosa, '' if ok else ': ' + str(dettaglio)[:500]))


def scrivi(p, dati):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'wb') as f:
        f.write(dati if isinstance(dati, bytes) else dati.encode())


def cronaca(p, avatar='Vera', eventi=3, extra=''):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with contextlib.closing(sqlite3.connect(p)) as db:
        db.executescript('CREATE TABLE partite (id INTEGER PRIMARY KEY, avatar TEXT NOT NULL);'
                         'CREATE TABLE eventi (id INTEGER PRIMARY KEY, partita INTEGER, tipo TEXT);' + extra)
        db.execute('INSERT INTO partite (avatar) VALUES (?)', (avatar,))
        db.executemany('INSERT INTO eventi (partita, tipo) VALUES (1, ?)', [('dialogo',)] * eventi)
        db.commit()


def appunti(p, extra=''):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with contextlib.closing(sqlite3.connect(p)) as db:
        db.executescript('CREATE TABLE appunti (id INTEGER PRIMARY KEY, tipo TEXT NOT NULL, titolo TEXT NOT NULL);'
                         "INSERT INTO appunti (tipo, titolo) VALUES ('nota', 'la grotta'); PRAGMA user_version = 1;" + extra)


def sito(radice, nome, pieno=True, avatar='Vera'):
    """Un sito pubblicato (vuoto) o con una partita; rende i suoi Luoghi."""
    s, sv = os.path.join(radice, nome), os.path.join(radice, nome + '-salvataggi')
    pr = os.path.join(s, 'privato')
    os.makedirs(os.path.join(pr, 'appunti'))
    os.makedirs(sv)
    scrivi(os.path.join(pr, '.htaccess'), 'Require all denied\n')
    if pieno:
        cronaca(os.path.join(pr, 'cronaca.sqlite'), avatar)
        appunti(os.path.join(pr, 'appunti', 'appunti.sqlite'))
        for n, d in (('appunti/ritratti/png-005.png', PNG), ('ritratti/storico.json', '[]'), ('vivo.json', '{"a": 1}'),
                     ('ritratti/stato.json', '{"gioco": "/casa/di/qualcuno"}'), ('cronista.log', 'percorsi'),
                     ('schermate/2026/20261223-101500-01.png', PNG), ('schermate/miniature/2026/20261223-101500-01.png', PNG),
                     ('telemetria/preferenze', 'carta=si\n'), ('telemetria/interruttore', 'acceso'),
                     ('diario_gioco.txt', 'diario di ' + avatar), ('salvataggi/indice.json', '{}')):
            scrivi(os.path.join(pr, n), d)
        scrivi(os.path.join(sv, 'ultima6.001'), b'salvataggio di ' + avatar.encode())
        scrivi(os.path.join(sv, 'ultima6.002'), b'secondo di ' + avatar.encode())
        scrivi(os.path.join(sv, 'monkey.001'), b'un altro gioco')
    x = P.Luoghi(s, sv)
    x.ini = os.path.join(radice, nome + '.ini')
    return x


def foto(x):
    """Tutto cio' che c'e' nel sito e fra i salvataggi: {percorso: sha256}."""
    r = {}
    for base in (x.privato, x.salvataggi):
        for d, _, ff in os.walk(base):
            for f in ff:
                p = os.path.join(d, f)
                r[os.path.relpath(p, os.path.dirname(x.sito))] = P.sha256(p) if not os.path.islink(p) else 'link'
    return r


def avatar_di(x):
    with contextlib.closing(sqlite3.connect(os.path.join(x.privato, 'cronaca.sqlite'))) as db:
        return db.execute('SELECT avatar FROM partite').fetchone()[0]


def rifiuta(cosa, x, archivio, parola, **kw):
    prima = foto(x)
    try:
        P.importa(x, archivio, **kw)
        prova(cosa, False, 'importato')
    except P.Errore as e:
        prova(cosa, parola in str(e) and foto(x) == prima, 'dice «%s»%s' % (e, '' if foto(x) == prima else ', e ha toccato il sito'))


def archivio(p, voci, manifesto=None, extra=()):
    """Un archivio scritto a mano: voci {nome: byte}; manifesto: modifiche al manifesto giusto; extra: TarInfo in piu'."""
    m = {'programma': 'ultima6-ita', 'formato': 1, 'versione': '0.10.0', 'creata': '2026-12-23T10:00:00+01:00', 'schermate': True,
         'riassunto': {'partite': [], 'salvataggi': 0, 'schermate': 0, 'appunti': False, 'byte': 0},
         'file': {n: {'byte': len(d), 'sha256': hashlib.sha256(d).hexdigest()} for n, d in voci.items()}}
    m.update(manifesto or {})
    with tarfile.open(p, 'w:gz') as t:
        for n, d in [(P.MANIFESTO, json.dumps(m).encode())] + list(voci.items()):
            i = tarfile.TarInfo(n)
            i.size = len(d)
            t.addfile(i, io.BytesIO(d))
        for i in extra:
            t.addfile(i)
    return p


def main():
    t = tempfile.mkdtemp(prefix='u6-partita-')
    P.COPIE = os.path.join(t, 'copie')
    # il lucchetto del gioco: quello di una build finta, cosi' la prova riesce anche mentre si gioca davvero
    P.ROOT = os.path.join(t, 'progetto')
    os.makedirs(os.path.join(P.ROOT, 'build'))
    try:
        a = sito(t, 'a')
        scrivi(a.ini, '[scummvm]\nmusic_volume=100\nsavepath=/casa/di/qualcuno\nbrowser_lastpath=/x\nlast_window_width=1920\nshader=interpolation/sharp-bilinear-simple.glslp\nsoundfont=/casa/di/qualcuno.sf2\n\n[ultima6]\nlanguage=it\n')
        os.symlink('/etc/passwd', os.path.join(a.privato, 'schermate', 'fuori.png'))
        prima = foto(a)
        with P.fermo(a):
            f, m, saltati = P.esporta(a)
        nomi = set(m['file'])
        prova('esporta: ci sono cronaca, appunti, schermate, preferenze, salvataggi', {
            'privato/cronaca.sqlite', 'privato/appunti/appunti.sqlite', 'privato/telemetria/preferenze', 'scummvm/ultima6.002',
            'privato/schermate/2026/20261223-101500-01.png', 'privato/appunti/ritratti/png-005.png'} <= nomi, sorted(nomi))
        prova('esporta: restano fuori stato dal vivo, registri, percorsi della macchina e gli altri giochi', not {
            'privato/vivo.json', 'privato/cronista.log', 'privato/ritratti/stato.json', 'privato/salvataggi/indice.json',
            'privato/.htaccess', 'scummvm/monkey.001'} & nomi, sorted(nomi))
        prova('esporta: un collegamento simbolico si salta e lo si dice', saltati == ['schermate/fuori.png'], saltati)
        prova('esporta: il sito resta com\'era', foto(a) == prima)
        prova('esporta: l\'archivio lo legge solo chi gioca', os.stat(f).st_mode & 0o077 == 0, oct(os.stat(f).st_mode))
        with tarfile.open(f) as tar:
            tutto = b''.join(tar.extractfile(i).read() for i in tar)
            prova('esporta: niente nomi utente ne\' percorsi', b'/casa/di' not in tutto and not any(i.uname or i.uid for i in tar))
        with P.fermo(a):
            f2, m2, _ = P.esporta(a, schermate=False)
        prova('esporta --senza-schermate', not any('schermate' in n for n in m2['file']) and f2 != f, sorted(m2['file']))

        b = sito(t, 'b', pieno=False)
        P.importa(b, f)
        fa, fb = foto(a), foto(b)
        uguali = [n for n in nomi if n.startswith('privato/') and 'cronaca' not in n and fb.get('b/' + n) != fa.get('a/' + n)]
        prova('importa su un sito nuovo: tutto torna', not uguali and avatar_di(b) == 'Vera'
              and fb['b-salvataggi/ultima6.001'] == fa['a-salvataggi/ultima6.001'], uguali)
        with open(b.ini) as g:
            ini = g.read()
        prova('importa: le impostazioni di ScummVM, col solo percorso del gioco di qui', 'music_volume=100' in ini
              and 'language=it' in ini and 'last_window' not in ini and 'soundfont' not in ini
              and 'shader=interpolation/sharp-bilinear-simple.glslp\n' in ini and [r for r in ini.splitlines() if 'path' in r]
              == ['path=' + os.path.join(P.ROOT, 'build', 'ul6')], ini)
        prova('importa: niente resti', not [x for x in os.listdir(b.privato) + os.listdir(b.salvataggi) if x.startswith('.importa')])
        prova('importa: la cartella degli appunti resta scrivibile dal server web',
              os.stat(os.path.join(b.privato, 'appunti')).st_mode & 0o777 == 0o770)

        c = sito(t, 'c', avatar='Ugo')
        rifiuta('importa su una partita che c\'e\': si rifiuta', c, f, '--sostituisci')
        copie = set(os.listdir(P.COPIE))
        P.importa(c, f, sostituisci=True)
        nuove = [x for x in os.listdir(P.COPIE) if x not in copie]
        prova('importa --sostituisci: la partita nuova al suo posto', avatar_di(c) == 'Vera'
              and foto(c)['c-salvataggi/ultima6.001'] == fa['a-salvataggi/ultima6.001'])
        prova('importa --sostituisci: via lo stato dal vivo di prima, resta il registro e gli altri giochi',
              'c/privato/vivo.json' not in foto(c) and 'c/privato/cronista.log' in foto(c) and 'c-salvataggi/monkey.001' in foto(c)
              and 'c/privato/.htaccess' in foto(c), sorted(foto(c)))
        d = sito(t, 'd', pieno=False)
        P.importa(d, os.path.join(P.COPIE, nuove[0]))
        prova('importa --sostituisci: quella di prima e\' in copie/, e si rimette', len(nuove) == 1 and avatar_di(d) == 'Ugo', nuove)

        # lo slot di «Riprendi il viaggio», e le date
        a.ini = os.path.join(t, 'slot.ini')
        os.utime(os.path.join(a.salvataggi, 'ultima6.001'), (1700000000, 1700000000))
        slot = {}
        for nome, riga in (('giusto', 'u6it_journey_slot=2\n'), ('senza', ''), ('sparito', 'u6it_journey_slot=77\n')):
            scrivi(a.ini, '[scummvm]\nmusic_volume=9\n\n[ultima6]\n' + riga)
            with P.fermo(a):
                af, _, _ = P.esporta(a)
            q = sito(t, 'slot-' + nome, avatar='Pia')
            scrivi(q.ini, '[scummvm]\nmusic_volume=55\n\n[altro]\nnewgame=true\n\n[ultima6]\ngameid=ultima6\n'
                          'newgame=true\nnewgamedata/name=Pia\nu6it_journey_slot=7\n\n[fine]\nnewgame=true\n')
            P.importa(q, af, sostituisci=True)
            with open(q.ini) as g:
                slot[nome] = g.read()
        prova('--sostituisci: «Riprendi il viaggio» segue lo slot dell\'archivio, e le impostazioni di qui restano',
              slot['giusto'] == '[scummvm]\nmusic_volume=55\n\n[altro]\nnewgame=true\n\n[ultima6]\nu6it_journey_slot=2\n'
              'gameid=ultima6\nnewgamedata/name=Pia\n\n[fine]\nnewgame=true\n', slot['giusto'])
        prova('--sostituisci: un eroe creato qui e mai salvato (newgame) non passa davanti alla partita importata',
              all('newgame=' not in s.split('[ultima6]')[1].split('[fine]')[0] for s in slot.values()), slot)
        prova('--sostituisci: senza slot, o con un salvataggio che non c\'e\', si va per data',
              all('journey' not in slot[k] and 'music_volume=55' in slot[k] for k in ('senza', 'sparito')), slot)
        prova('le date dei salvataggi restano',
              int(os.stat(os.path.join(q.salvataggi, 'ultima6.001')).st_mtime) == 1700000000)

        # la cartella propria di gioca.sh, e quella comune di prima che gioca.sh non ha ancora copiato
        comune, os.environ['HOME'] = os.path.join(t, 'casa', '.local', 'share', 'scummvm', 'saves'), os.path.join(t, 'casa')
        for k in ('XDG_DATA_HOME', 'XDG_CONFIG_HOME', 'SCUMMVM_SAVEPATH'):
            os.environ.pop(k, None)
        P.DATI = os.path.join(t, 'casa', '.local', 'share', 'ultima6-ita')
        scrivi(os.path.join(comune, 'ultima6-1.003'), b'di prima')
        g = sito(t, 'g', avatar='Gea')
        x = P.Luoghi(g.sito)
        prova('i salvataggi non ancora copiati si leggono dalla cartella comune, col nome di gioca.sh',
              x.salvataggi == os.path.join(P.DATI, 'salvataggi') and list(x.file_salvataggi()) == ['ultima6.003'], x.file_salvataggi())
        rifiuta('e contano come una partita che c\'e\'', x, f, 'salvataggio')
        with contextlib.redirect_stdout(io.StringIO()) as detto:
            P.importa(x, f, sostituisci=True)
        prova('--sostituisci li mette nella copia, non tocca la cartella comune, e gioca.sh non li mescolera\' ai nuovi',
              '1 salvataggio' in detto.getvalue() and os.listdir(comune) == ['ultima6-1.003'] and os.path.exists(x.segno)
              and sorted(P.Luoghi(g.sito).file_salvataggi()) == ['ultima6.001', 'ultima6.002'], detto.getvalue())

        # un guasto a meta': si rimette com'era
        e = sito(t, 'e', avatar='Ada')
        prima, vero = foto(e), P.permessi
        P.permessi = lambda *_: (_ for _ in ()).throw(OSError('disco pieno'))
        try:
            P.importa(e, f, sostituisci=True)
            prova('un errore a meta\' rimette tutto com\'era', False, 'nessun errore')
        except OSError:
            prova('un errore a meta\' rimette tutto com\'era', foto(e) == prima, set(foto(e).items()) ^ set(prima.items()))
        finally:
            P.permessi = vero

        # gioco aperto, cronista acceso
        os.makedirs(os.path.join(P.ROOT, 'build', 'ul6'))
        for p, parola in ((os.path.join(P.ROOT, 'build', 'ul6'), 'aperto'), (os.path.join(b.privato, 'cronista.lock'), 'cronista')):
            if not os.path.exists(p):
                scrivi(p, '')
            fd = os.open(p, os.O_RDONLY)
            fcntl.flock(fd, fcntl.LOCK_EX)
            rifiuta('%s in uso: non importa' % os.path.basename(p), b, f, parola, sostituisci=True)
            os.close(fd)

        # archivi guasti o costruiti apposta
        v = sito(t, 'v', pieno=False)
        z = os.path.join(t, 'z.tar.gz')
        with open(f, 'rb') as g:
            scrivi(z, g.read()[:-200])
        rifiuta('archivio troncato', v, z, 'non si legge')
        scrivi(z, 'ciao')
        rifiuta('non e\' un archivio', v, z, 'non si legge')
        for nome in ('../fuori.txt', '/etc/cron.d/x', 'privato/shell.php', 'privato/.htaccess', 'privato/appunti/x.php',
                     'privato/schermate/../../api.php', 'scummvm/../x', 'privato/appunti/.nascosto.png'):
            rifiuta('nome non ammesso: %s' % nome, v, archivio(z, {nome: b'x'}), 'una partita non ha')
        link = tarfile.TarInfo('privato/schermate/a.png')
        link.type, link.linkname = tarfile.SYMTYPE, '/etc/passwd'
        rifiuta('una voce fuori dal manifesto', v, archivio(z, {}, extra=[link]), 'non e\' nel manifesto')
        rifiuta('un collegamento al posto di un file', v, archivio(z, {}, {'file': {
            'privato/schermate/a.png': {'byte': 0, 'sha256': hashlib.sha256(b'').hexdigest()}}}, [link]), 'non e\' il file')
        rifiuta('un file diverso dal manifesto', v, archivio(z, {'privato/schermate/a.png': PNG}, {'file': {
            'privato/schermate/a.png': {'byte': len(PNG), 'sha256': '0' * 64}}}), 'rovinato')
        rifiuta('un file che manca', v, archivio(z, {}, {'file': {
            'privato/diario_gioco.txt': {'byte': 1, 'sha256': '0' * 64}}}), 'mancano')
        rifiuta('un PNG che non e\' un\'immagine', v, archivio(z, {'privato/schermate/a.png': b'<?php'}), 'immagine')
        rifiuta('fatto da una versione piu\' nuova', v, archivio(z, {}, {'versione': '99.0.0'}), 'prima aggiorna')
        rifiuta('manifesto guasto', v, archivio(z, {}, {'file': [1]}), 'guasto')
        rifiuta('archivio di altro', v, archivio(z, {}, {'programma': 'x'}), 'non e\' un archivio')
        for cosa, fa_, parola in (
                ('una cronaca con un trigger', lambda p: cronaca(p, extra='CREATE TRIGGER x AFTER INSERT ON eventi BEGIN DELETE FROM partite; END;'), 'trigger'),
                ('una cronaca con una vista', lambda p: cronaca(p, extra='CREATE VIEW x AS SELECT 1;'), 'view'),
                ('una cronaca che non e\' un database', lambda p: scrivi(p, 'ciao' * 20), 'non e\' un database')):
            q = os.path.join(t, 'q', 'c.sqlite')
            shutil.rmtree(os.path.dirname(q), ignore_errors=True)
            fa_(q)
            with open(q, 'rb') as g:
                rifiuta(cosa, v, archivio(z, {'privato/cronaca.sqlite': g.read()}), parola)
        q = os.path.join(t, 'q', 'a.sqlite')
        appunti(q, 'CREATE VIEW spunte AS SELECT 1;')
        with open(q, 'rb') as g:
            rifiuta('degli appunti con una vista', v, archivio(z, {'privato/appunti/appunti.sqlite': g.read()}), 'appunti')
    finally:
        shutil.rmtree(t)
    print('prove di partita.py: %d su %d' % (sum(esiti), len(esiti)))
    return 0 if all(esiti) else 1


if __name__ == '__main__':
    sys.exit(main())
