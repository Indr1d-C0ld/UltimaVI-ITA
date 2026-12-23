#!/usr/bin/env python3
"""Le prove della Biblioteca dell'Avatar (onde 2 e 4): i dati fissi e l'azione 'biblioteca' di api.php.

    python3 mappa/strumenti/prova_biblioteca.py          tutte (esce con 0 solo se passano)
    python3 mappa/strumenti/prova_biblioteca.py --dati   solo i dati (senza PHP)

1. I dati: dati/biblioteca.json e' quello che genera_biblioteca.py scriverebbe oggi (non e' rimasto indietro rispetto a
   libri.json, al catalogo dei dialoghi e a questo script) e ogni frase che riconosce un mantra o una canzone sta nel
   copione del suo personaggio (genera_biblioteca.controlla()).
2. L'API: un sito temporaneo (i file PHP copiati, dati/ collegato) con una cronaca seminata a mano, servito da
   mappa/servi.sh su una porta libera fra 8582 e 8589; si chiede api.php?azione=biblioteca e si controlla che cosa
   torna: letture (dal cubo e dagli eventi grezzi, la prima volta col luogo), mantra sentiti solo dal personaggio
   giusto e solo nelle sue righe (non in quelle dell'Avatar), le sillabe con la regex, la canzone col ritornello fino
   all'ultima ripetizione, gli strumenti, le note, «Pietre», i campi dissolti, le meditazioni, il passo della
   Singolarita', le strofe del bardo; un'altra partita non vede niente della prima; una cronaca senza conversazioni
   risponde lo stesso; senza cronaca, tutto vuoto.
3. La Cronologia (onda 4): dati/cronologia.json e' quello che il generatore scriverebbe; l'API la compone ai tre livelli
   di spoiler salvati negli appunti: con «Nessuno» solo cio' che si e' letto o sentito, senza note e senza dire quanto
   manca per era; con «Prudente» lo stesso, con le note; con «Tutto» ogni era, le voci non sentite senza la battuta. In
   nessun livello la risposta porta le parole di una voce non sentita.
Gli schemi delle tabelle si leggono dai sorgenti del cronista (cronista.py, registro.py, aggregati.py) senza importarli.
"""
import ast
import json
import os
import shutil
import signal
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.request

QUI = os.path.dirname(os.path.abspath(__file__))
MAPPA = os.path.dirname(QUI)
WEB = os.path.join(MAPPA, 'web')
sys.path.insert(0, QUI)
import genera_biblioteca  # noqa: E402

FALLITE = []
PROVE = 0


def prova(cond, nome):
    global PROVE
    PROVE += 1
    if not cond:
        FALLITE.append(nome)
        print('FALLITA:', nome)


# --- 1. i dati ----------------------------------------------------------------------------------------------------
def prove_dati():
    dati = genera_biblioteca.componi()
    problemi = genera_biblioteca.controlla(dati)
    for p in problemi:
        print('  ', p)
    prova(not problemi, 'genera_biblioteca: ogni frase sta nel copione del suo personaggio')
    with open(os.path.join(WEB, 'dati', 'biblioteca.json'), encoding='utf-8') as f:
        scritto = json.load(f)
    prova(scritto == json.loads(json.dumps(dati, ensure_ascii=False)),
          'dati/biblioteca.json e\' aggiornato (python3 mappa/strumenti/genera_biblioteca.py)')
    prova(len(scritto['testi']) == 128, '128 testi')
    prova(all(v['tipo'] in {t['id'] for t in scritto['tipi']} for v in scritto['testi'].values()), 'ogni testo ha un tipo noto')
    prova(scritto['testi']['76']['luogo'] == 'Biblioteca del Lycaeum', 'il Libro perduto dei mantra sta al Lycaeum')
    prova(scritto['testi']['17']['luogo'] == 'Cripte di Moonglow', 'la cripta di Beyvin sta nelle Cripte di Moonglow')
    prova(scritto['testi']['120'].get('dono') == 1, 'il permesso di Lenora e\' un dono, senza luogo')
    prova(len(scritto['taccuino']['mantra']) == 8 and [m['altare'] for m in scritto['taccuino']['mantra']] == list(range(192, 200)),
          'otto mantra, negli altari 192-199')
    prova(not any(len(p['gargoyle'].split()) > genera_biblioteca.PAROLE_GLOSSARIO for p in scritto['taccuino']['parole_scritte']),
          'nel glossario niente pagine intere dei libri gargoyle')


# --- 2. l'API -----------------------------------------------------------------------------------------------------
def prove_dati_cronologia():
    with open(os.path.join(WEB, 'dati', 'cronologia.json'), encoding='utf-8') as f:
        scritto = json.load(f)
    prova(scritto == json.loads(json.dumps(genera_biblioteca.cronologia(), ensure_ascii=False)),
          'dati/cronologia.json e\' aggiornato (python3 mappa/strumenti/genera_biblioteca.py)')
    ere = scritto['ere']
    prova([k for e in ere for k in e['testi'] if 62 <= k <= 66] == [62, 63, 64, 65, 66], 'i libri 62-66 nell\'ordine della storia')
    npc = {v['npc'] for e in ere for v in e['voci']}
    prova({150, 86, 83, 163, 162, 136, 35, 189, 190, 191} <= npc, 'Zeke, Yorl, Gideon, Finn, Seggallion, Taynith, Ephemerides e le tre statue')
    id_voci = [v['id'] for e in ere for v in e['voci']]
    prova(len(id_voci) == len(set(id_voci)), 'gli id delle voci sono unici')
    prova(all(e.get('nota') or e.get('note_testi') for e in ere), 'ogni era ha una nota sulla saga')
    coll = genera_biblioteca.COLLEZIONI
    prova([c['id'] for c in coll] == ['beth', 'galleria', 'cripte', 'vie', 'lycaeum'], 'le cinque collezioni')


def schema(file, nome):
    with open(os.path.join(MAPPA, file), encoding='utf-8') as f:
        albero = ast.parse(f.read())
    for n in albero.body:
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == nome for t in n.targets):
            return ast.literal_eval(n.value)
    raise SystemExit('prova_biblioteca: %s non ha %s' % (file, nome))


def cronaca(percorso, conversazioni=True):
    db = sqlite3.connect(percorso)
    db.executescript(schema('cronista.py', 'SCHEMA'))
    db.executescript(schema('registro.py', 'SCHEMA'))
    db.executescript(schema('aggregati.py', 'SCHEMA'))
    if conversazioni:
        db.executescript(schema('registro.py', 'SCHEMA_CONV'))
    adesso = '2026-12-16T10:00:00Z'
    for pid in (1, 2):
        db.execute("INSERT INTO partite (id, avatar, inizio, ultimo) VALUES (?, 'Prova', ?, ?)", (pid, adesso, '2026-12-16T1%d:00:00Z' % pid))
    return db


def conteggio(db, partita, metrica, k1, k2, n):
    db.execute("INSERT INTO conteggi (partita, ambito, sessione, lettura, metrica, k1, k2, n) VALUES (?, 'partita', 0, 'vissuto', ?, ?, ?, ?)",
               (partita, metrica, k1, k2, n))


N = [0]


def evento(db, partita, tipo, dati, reale, x=0, y=0, z=0, gm=1000):
    N[0] += 1
    db.execute("INSERT INTO telemetria (partita, sessione, s, n, gm, x, y, z, ramo, tipo, dati, reale) VALUES (?,1,'SPROVA',?,?,?,?,?,1,?,?,?)",
               (partita, N[0], gm, x, y, z, tipo, json.dumps(dati), reale))


def conv(db, partita, npc, righe, reale, x=906, y=515, z=0):
    N[0] += 1
    db.execute("INSERT INTO conversazioni (partita, sessione, s, n, npc, reale_inizio, gm_inizio, x, y, z, righe) VALUES (?,1,'SPROVA',?,?,?,?,?,?,?,?)",
               (partita, N[0], npc, reale, 2000, x, y, z, json.dumps(righe, ensure_ascii=False)))


def png(t):
    return {'chi': 'png', 'testo': t}


def avatar(t):
    return {'chi': 'avatar', 'testo': t, 'parola': t, 'risposta': 1}


def semina(db):
    # letture: 76 dal cubo e dagli eventi (due volte, la prima a Britain), 59 solo dal cubo, 999 sconosciuto
    conteggio(db, 1, 'letture', '151', '76', 2)
    conteggio(db, 1, 'letture', '151', '59', 1)
    evento(db, 1, 'lettura', {'obj': 151, 'testo': 76}, '2026-12-16T10:05:00Z', 205, 109, 1)
    evento(db, 1, 'lettura', {'obj': 151, 'testo': 76}, '2026-12-16T10:01:00Z', 307, 419, 0, gm=233000)
    evento(db, 1, 'lettura', {'obj': 151, 'testo': 999}, '2026-12-16T10:02:00Z')
    evento(db, 1, 'lettura', {'obj': 151, 'testo': 126}, '2026-12-16T10:03:00Z', 81, 493, 0)
    for k1, k2, n in [('strumento', '153', 3), ('strumento', '157', 1), ('nota', '', 25), ('pietre', '', 2), ('campo_runa', '4', 1)]:
        conteggio(db, 1, 'usi', k1, k2, n)
    # Penumbra due volte; la stessa frase detta dall'Avatar o da un altro personaggio non conta
    riga_ahm = 'Infine Penumbra riapre gli occhi. "La parola che cercate è \'ahm\'."'
    conv(db, 1, 41, [avatar('mantra'), png(riga_ahm)], '2026-12-16T10:20:00Z')
    conv(db, 1, 41, [png(riga_ahm)], '2026-12-16T10:30:00Z')
    conv(db, 1, 12, [avatar('La parola che cercate è ahm'), png('"Il Mantra della Compassione è \'mu\'. Quello sulla vostra spalla è un ragno?"')], '2026-12-16T10:25:00Z')
    conv(db, 1, 59, [avatar('Il Mantra della Giustizia è beh')], '2026-12-16T10:26:00Z')
    conv(db, 1, 13, [png(riga_ahm)], '2026-12-16T10:27:00Z')
    conv(db, 1, 49, [avatar('canzone'), png('Culham canta per voi.'), png('"Pareva una salita da niente'), png('mi arrampicai sulla Spina del Serpente'),
                     png('"Cantate \'ra\', amici miei, cantate \'ra\'.'), png('Un canto che forti vi fa'),
                     png('"...Cantate \'ra\', amici miei, cantate \'ra\'!"'), png('"E ancora?"'), avatar('addio')], '2026-12-16T10:40:00Z', 100, 600)
    conv(db, 1, 189, [png('"Ripetete dopo di me il Mantra del Controllo."'), png('Un.... '), avatar('un')], '2026-12-16T10:50:00Z', 30, 30, 5)
    conv(db, 1, 190, [png('Un tempo ero una potente maga.')], '2026-12-16T10:51:00Z', 30, 30, 5)   # niente «Or....»
    conv(db, 1, 164, [png('"Essere chiamato Beh Lem, che significa \'soltanto uno\'. Non avere ancora ricevuto un vero nome."')], '2026-12-16T10:55:00Z')
    db.execute("INSERT INTO eventi (partita, reale, gioco, tipo, testo, x, y, z, rif) VALUES (1, '2026-12-16T11:00:00Z', '7-05-0161 22:00', 'canto', ?, 307, 419, 0, '4')",
               ('Al bivacco Iolo canta: «Sotto il cielo / la compagnia cammina»',))
    db.execute("INSERT INTO eventi (partita, reale, gioco, tipo, testo, rif) VALUES (1, '2026-12-16T11:01:00Z', NULL, 'canto', 'riga che non è una strofa', '4')")
    db.execute("INSERT INTO memoria (partita, chiave, valore) VALUES (1, 'meditati', '[193, 194, 12]')")
    db.execute("INSERT INTO passi (partita, quest, passo, reale) VALUES (1, 'sacra_missione', 'mantra', '2026-12-16T11:02:00Z')")
    db.commit()


def semina_cronologia(db):
    """La partita 1: il libro 62, Zeke e la statua di Mondain, le tessere di Taynith; la frase di Yorl la dice l'Avatar."""
    conteggio(db, 1, 'letture', '151', '62', 1)
    conv(db, 1, 150, [avatar('mondain'), png('"Fu una brutta faccenda, ma Mondain andava fermato."'), avatar('addio')], '2026-12-16T11:10:00Z')
    conv(db, 1, 189, [png('Ricordate come fosse ieri la vostra vittoria su Mondain...'),
                      png('...per frantumare la sua Gemma del Potere.'), png('La statua tace.'), avatar('addio')], '2026-12-16T11:11:00Z', 30, 30, 5)
    conv(db, 1, 136, [png('"Abisso, Montagne e Gorgo... non riesco a capire che cosa significhi."')], '2026-12-16T11:12:00Z')
    conv(db, 1, 86, [avatar('Io dico che fu opera di Mondain'), avatar('addio')], '2026-12-16T11:13:00Z')
    db.commit()


def spoiler(radice, livello):
    db = sqlite3.connect(os.path.join(radice, 'privato', 'appunti', 'appunti.sqlite'), timeout=10)
    db.execute('CREATE TABLE IF NOT EXISTS impostazioni (chiave TEXT PRIMARY KEY, valore TEXT)')
    db.execute("DELETE FROM impostazioni WHERE chiave = 'spoiler'")
    if livello is not None:
        db.execute("INSERT INTO impostazioni (chiave, valore) VALUES ('spoiler', ?)", (str(livello),))
    db.commit()
    db.close()


def prove_cronologia(porta, radice):
    tutte = genera_biblioteca.ERE
    for livello in (None, 0, 1, 2):
        spoiler(radice, livello)
        nome = 'cronologia, spoiler %s' % livello
        l = 1 if livello is None else livello
        r = chiedi(porta, '&partita=1')
        C = r['cronologia']
        ere = {x['id']: x for x in C['ere']}
        prova(C['spoiler'] == l, '%s: il livello %d (di serie «Prudente»)' % (nome, l))
        prova(not {v['id'] for x in tutte for v in x['voci']} & set(r['sentite']), '%s: le sue voci non stanno fra le canzoni' % nome)
        p = ere.get('prima', {})
        dette = [v['id'] for v in p.get('voci', []) if v['volte']]
        prova(dette == ['statua_mondain', 'zeke_battaglia'], '%s: Mondain e Zeke sentiti, Yorl no (la frase era vostra): %s' % (nome, dette))
        statua = [v for v in p.get('voci', []) if v['id'] == 'statua_mondain']
        prova(statua and len(statua[0]['righe']) == 2 and statua[0]['nome'] == 'La statua di Mondain', '%s: la statua, due righe su tre' % nome)
        prova(all(not v['righe'] and v['prima'] is None for x in C['ere'] for v in x['voci'] if not v['volte']),
              '%s: le voci non sentite senza parole' % nome)
        note = [x['nota'] for x in C['ere']] + [v['nota'] for x in C['ere'] for v in x['voci']] + [n for x in C['ere'] for n in dict(x['note_testi']).values()]
        if l < 2:
            prova(list(ere) == ['prima', 'falso_profeta'], '%s: solo le due ere cominciate: %s' % (nome, list(ere)))
            prova(all(v['volte'] for x in C['ere'] for v in x['voci']) and p['testi'] == [62] and ere['falso_profeta']['testi'] == [],
                  '%s: niente voci ne\' libri non trovati' % nome)
            prova(C['nascoste']['ere'] == len(tutte) - 2, '%s: le altre ere contate, senza nome' % nome)
        else:
            prova(list(ere) == [x['id'] for x in tutte] and C['nascoste']['ere'] == 0, '%s: tutte le ere, nell\'ordine' % nome)
            prova(sum(len(x['voci']) for x in C['ere']) == sum(len(x['voci']) for x in tutte), '%s: tutte le voci' % nome)
        if l == 0:
            prova(not any(note) and all(x['mancano'] is None for x in C['ere']) and C['nascoste']['note'] is True, '%s: niente note, niente conti per era' % nome)
        else:
            prova(p['nota'] and p['nota']['gioco'] == 'Ultima I', '%s: la nota della Prima Era' % nome)
            prova(p['mancano'] == 5, '%s: nella Prima Era mancano cinque ricordi: %s' % (nome, p['mancano']))
        vuota = chiedi(porta, '&partita=2')['cronologia']
        prova(len(vuota['ere']) == (len(tutte) if l == 2 else 0) and not any(v['volte'] for x in vuota['ere'] for v in x['voci']),
              '%s: la partita 2 non ha sentito niente' % nome)
    spoiler(radice, None)


def porta_libera():
    for p in range(8582, 8590):
        with socket.socket() as s:
            try:
                s.bind(('127.0.0.1', p))
                return p
            except OSError:
                continue
    raise SystemExit('prova_biblioteca: nessuna porta libera fra 8582 e 8589')


def sito(radice):
    os.makedirs(radice)
    for nome in os.listdir(WEB):
        if nome in ('privato',):
            continue
        sorgente = os.path.join(WEB, nome)
        if nome.endswith('.php') or nome == 'inc':
            (shutil.copytree if os.path.isdir(sorgente) else shutil.copy2)(sorgente, os.path.join(radice, nome))
        else:
            os.symlink(sorgente, os.path.join(radice, nome))
    os.makedirs(os.path.join(radice, 'privato', 'appunti'))


def chiedi(porta, parametri=''):
    with urllib.request.urlopen('http://127.0.0.1:%d/api.php?azione=biblioteca%s' % (porta, parametri), timeout=20) as r:
        return json.load(r)


def prove_api():
    if not shutil.which('php'):
        print('prova_biblioteca: manca PHP, salto le prove dell\'API')
        return
    tmp = tempfile.mkdtemp(prefix='prova_biblioteca.')
    radice = os.path.join(tmp, 'sito')
    sito(radice)
    porta = porta_libera()
    proc = subprocess.Popen([os.path.join(MAPPA, 'servi.sh'), str(porta)], env=dict(os.environ, U6_SITO=radice),
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    try:
        for _ in range(100):
            try:
                with socket.create_connection(('127.0.0.1', porta), timeout=0.2):
                    break
            except OSError:
                time.sleep(0.1)
        # senza cronaca: tutto vuoto
        r = chiedi(porta)
        prova(r['partita'] == 0 and r['letture'] == {} and r['sentite'] == {}, 'senza cronaca: niente')
        prova(r['cronologia']['ere'] == [] and r['cronologia']['spoiler'] == 1, 'senza cronaca: la cronologia e\' bianca')
        db = cronaca(os.path.join(radice, 'privato', 'cronaca.sqlite'))
        semina(db)
        semina_cronologia(db)
        db.close()
        r = chiedi(porta, '&partita=1')
        L, S = r['letture'], r['sentite']
        prova(r['tabelle'] == {'cubo': True, 'telemetria': True, 'conversazioni': True, 'eventi': True}, 'le quattro fonti ci sono')
        prova(set(L) == {'59', '62', '76', '126'}, 'letture: 59, 62, 76, 126 (il 999 sconosciuto no): %s' % sorted(L))
        prova(L['76']['n'] == 2 and L['76']['prima']['luogo'] == 'Britain' and L['76']['prima']['reale'] == '2026-12-16T10:01:00Z',
              'il 76 letto due volte, la prima a Britain')
        prova(L['76']['prima']['gioco'] is not None, 'la prima lettura ha la data di gioco')
        prova(L['59']['n'] == 1 and L['59']['prima'] is None, 'il 59 solo dal cubo: senza prima volta')
        prova(L['126']['n'] == 1, 'il 126 solo dagli eventi grezzi: contato')
        prova(S.get('onesta', {}).get('volte') == 2 and S['onesta']['prima']['nome'] == 'Penumbra' and S['onesta']['prima']['luogo'] == 'Moonglow',
              'ahm: due volte da Penumbra, a Moonglow')
        prova("'ahm'" in S['onesta']['righe'][0], 'ahm: la riga detta')
        prova('compassione' in S, 'mu da Nan')
        prova('giustizia' not in S, 'la frase detta dall\'Avatar non conta')
        prova('ariana' not in S and S['onesta']['volte'] == 2, 'la frase di Penumbra detta da un altro non conta')
        prova(S.get('controllo', {}).get('righe') == ['Un.... '] and 'passione' not in S, 'la sillaba Un da Mondain; «Un tempo» di Minax no')
        prova(S.get('beh_lem', {}).get('prima', {}).get('npc') == 164, 'Beh Lem tradotto da Beh Lem')
        c = S.get('culham', {}).get('righe', [])
        prova(len(c) == 5 and c[0].startswith('"Pareva') and c[-1].startswith('"...Cantate'), 'la canzone di Culham fino all\'ultimo ritornello: %d righe' % len(c))
        prova(S.get('valore', {}).get('nota') == 'nella sua canzone', 'ra nella canzone di Culham, con la nota')
        prova(r['strumenti'] == [{'obj': 153, 'n': 3}, {'obj': 157, 'n': 1}] and r['note'] == 25 and r['pietre'] == 2, 'strumenti, note e Pietre')
        prova(r['campi'] == [4], 'il campo del Sacrificio dissolto')
        prova(r['meditati'] == [193, 194], 'meditati: 193 e 194 (il 12 no)')
        prova(r['singolarita'] is True, 'il Mantra della Singolarita\' pronunciato')
        prova(len(r['strofe']) == 1 and r['strofe'][0]['cantore'] == 'Iolo' and r['strofe'][0]['versi'] == ['Sotto il cielo', 'la compagnia cammina']
              and r['strofe'][0]['luogo'] == 'Britain', 'la strofa di Iolo, a Britain (la riga storta no)')
        r2 = chiedi(porta, '&partita=2')
        prova(r2['letture'] == {} and r2['sentite'] == {} and r2['strofe'] == [] and r2['singolarita'] is False, 'la partita 2 non vede la 1')
        rc = chiedi(porta, '&partita=0')
        prova('76' in rc['letture'] and 'onesta' in rc['sentite'], 'la carriera vede tutto')
        prove_cronologia(porta, radice)
        # una cronaca senza la tabella delle conversazioni
        os.remove(os.path.join(radice, 'privato', 'cronaca.sqlite'))
        db = cronaca(os.path.join(radice, 'privato', 'cronaca.sqlite'), conversazioni=False)
        conteggio(db, 1, 'letture', '151', '76', 1)
        db.commit()
        db.close()
        r = chiedi(porta, '&partita=1')
        prova(r['tabelle']['conversazioni'] is False and r['sentite'] == {} and '76' in r['letture'], 'senza conversazioni: le letture si', )
    finally:
        try:
            os.killpg(proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        proc.wait(timeout=10)
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    prove_dati()
    prove_dati_cronologia()
    if '--dati' not in sys.argv[1:]:
        prove_api()
    print('prova_biblioteca: %d prove, %d fallite' % (PROVE, len(FALLITE)))
    sys.exit(1 if FALLITE else 0)


if __name__ == '__main__':
    main()
