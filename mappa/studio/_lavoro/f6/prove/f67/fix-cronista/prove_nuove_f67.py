

def strofa_attiva(c):
    """La strofa nel file, come la ricorda la memoria 'canto' della partita (None se nessuna)."""
    m = c.mem.get('canto') or {}
    return next((v for v in m.get('attesa', []) if v['n'] == m.get('attiva')), None)


def strofa_di(riga):
    """I versi di una riga 'canto' della Cronaca, senza la testa «Al bivacco Iolo canta: «»."""
    return riga[riga.find('«') + 1:].rstrip('»') if '«' in riga else riga


def dos_con(liv=None, veicolo=None, senza=(), con=(), **kw):
    """Uno stato DOS (dos()) con i livelli di qualche compagno ({n: livello}), un mezzo, chi non c'e' e chi c'e' in piu'
    (Gwenno, 66)."""
    s = dos(**kw)
    for m in s['compagnia']:
        if liv and m['n'] in liv:
            m['liv'] = liv[m['n']]
    s['compagnia'] = [m for m in s['compagnia'] if m['n'] not in senza]
    for n, nome in con:
        s['compagnia'].append({'n': n, 'nome': nome, 'x': s['x'], 'y': s['y'], 'z': s['z'], 'liv': 3, 'pf': 60,
                               'pfmax': 60, 'esp': 300, 'stato': 0, 'obj': 386})
    if veicolo:
        s['veicolo'] = veicolo
    return s


@prova('F6.7')
def canto_una_cosa_sola(e):
    """D30 (a), TELEMETRIA.md §10.4: due imprese che parlano della stessa cosa sono una sola anche quando la cosa e' un
    luogo, un livello, il grado di un compagno o un mezzo (collaudo del 14/10/2026, f67/col-cronista-dos/doppioni.py):
    il primo arrivo al Relitto e «Il relitto», Stonegate e «La porta di pietra», la prima discesa e «Nel buio», Dupre
    al quarto livello e «Fama crescente», la nave e «Capitano»; resta la piu' importante, il traguardo, e al bivacco
    si canta una volta sola. Il luogo vale anche fra un canto e l'altro: cantato il Relitto, «Il relitto» non torna.
    Una cella della prigione di Yew non e' Yew («Dietro le sbarre»), e un luogo dentro una condizione con altre parti
    non e' l'arrivo li' (Sherry portata a Jhelom)."""
    casi = (('relitto', dict(x=426, y=934, z=0), 'traguardo:relitto', ('Relitto ci',)),
            ('stonegate', dict(x=607, y=285, z=0), 'traguardo:stonegate', ('Stonegate ci',)),
            ('discesa', dict(x=84, y=105, z=1), 'traguardo:g_dungeon_1', ('Giù nel', 'Sotto la terra')),
            ('dupre', dict(liv={2: 4}), 'traguardo:g_livello_4', ('Dupre',)),
            ('nave', dict(x=350, y=500, z=0, veicolo=412), 'traguardo:g_nave', ('nave',)))
    for nome, kw, chiave, mai in casi:
        sito = Sito('canto_una_' + nome)
        c = sito.cronista()
        sito.scrivi(dos(ora='09:00'))
        c.giro()
        sito.scrivi(dos_con(ora='10:00', **kw))
        c.giro()
        tipi = [t for t, _, _ in righe(c)]
        e.vero({'luogo', 'livello', 'livello_personaggio', 'veicolo'} & set(tipi) and 'traguardo' in tipi,
               '%s: la riga del fatto e quella del traguardo ci sono: %s' % (nome, tipi))
        att = strofa_attiva(c)
        e.uguale((att or {}).get('chiavi'), [chiave], '%s: una impresa sola, il traguardo' % nome)
        sito.scrivi(bivacco(dos_con(ora='20:00', **kw)))
        c.giro()
        r = canti(c)
        e.vero(len(r) == 1 and not any(x in strofa_di(r[0][0]) for x in mai),
               '%s: al bivacco una strofa, senza %s: %r' % (nome, ' ne\' '.join(mai), r))
        c.db.close()
    # il Relitto visto da sei caselle (nel disco del luogo, fuori dal raggio del traguardo), cantato; poi il traguardo
    sito = Sito('canto_una_relitto_dopo')
    c = sito.cronista()
    sito.scrivi(dos(ora='09:00'))
    c.giro()
    sito.scrivi(dos(ora='10:00', x=432, y=934, z=0))
    c.giro()
    e.uguale((strofa_attiva(c) or {}).get('chiavi'), ['luogo:Shipwreck'], 'il Relitto da sei caselle: l\'arrivo')
    sito.scrivi(bivacco(dos(ora='20:00', x=432, y=934, z=0)))
    c.giro()
    e.uguale(len(canti(c)), 1, 'cantato il Relitto')
    sito.scrivi(bivacco(dos(ora='20:30', x=426, y=934, z=0)))
    c.giro()
    e.vero('relitto' in [rif for _, _, rif in righe(c, tipo='traguardo')], 'poi il traguardo «Il relitto»')
    e.vero(all('traguardo:relitto' not in v['chiavi'] for v in (c.mem.get('canto') or {}).get('attesa') or []),
           '«Il relitto» non torna dopo il Relitto cantato: %r'
           % [v['chiavi'] for v in (c.mem.get('canto') or {}).get('attesa') or []])
    # le condizioni che non sono l'arrivo in un luogo
    cb = c.canto
    sogg = lambda tipo, rif: (cb.impresa(tipo, 'x', rif, 0, 0, 0, 4) or {}).get('soggetti')  # noqa: E731
    e.vero(not [x for x in sogg('traguardo', 'dietro_le_sbarre') or [] if x.startswith('luogo:')],
           '«Dietro le sbarre» (una cella a venti caselle dal centro di Yew) non e\' Yew: %r'
           % sogg('traguardo', 'dietro_le_sbarre'))
    e.vero('luogo:Jhelom' not in (sogg('quest', 'runa_valore/sherry') or []),
           'Sherry portata a Jhelom non e\' l\'arrivo a Jhelom: %r' % sogg('quest', 'runa_valore/sherry'))
    e.vero('luogo:Cove' in (sogg('quest', 'prime_piste/cove') or []),
           '«Hai raggiunto Cove» e\' l\'arrivo a Cove: %r' % sogg('quest', 'prime_piste/cove'))
    c.db.close()


@prova('F6.7')
def canto_bardo_di_se(e):
    """Il bardo non canta di se' (TELEMETRIA.md §10.4; collaudo del 14/10/2026, f67/col-cronista-dos/bardo_di_se.py):
    Iolo che sale al quarto livello non e' nel canto di Iolo (resta «Fama crescente»); senza Iolo, Gwenno conosciuta e
    poi nella compagnia non e' nel canto di Gwenno, e senza altre imprese il bivacco non canta."""
    sito = Sito('canto_di_se_iolo')
    c = sito.cronista()
    sito.scrivi(dos(ora='09:00'))
    c.giro()
    sito.scrivi(dos_con(ora='10:00', liv={4: 4}))
    c.giro()
    e.vero(('livello_personaggio', 'Iolo sale al livello 4.', '4') in righe(c), 'la riga «Iolo sale al livello 4.»')
    e.uguale((strofa_attiva(c) or {}).get('chiavi'), ['traguardo:g_livello_4'], 'nel canto di Iolo resta il traguardo')
    sito.scrivi(bivacco(dos_con(ora='20:00', liv={4: 4})))
    c.giro()
    r = canti(c)
    e.vero(len(r) == 1 and r[0][0].startswith('Al bivacco Iolo canta: «') and 'Iolo' not in strofa_di(r[0][0]),
           'Iolo non canta di se\': %r' % r)
    c.db.close()
    sito = Sito('canto_di_se_gwenno')
    c = sito.cronista()
    sito.scrivi(dos_con(ora='09:00', senza=(4,)))
    c.giro()
    sito.scrivi(dos_con(ora='10:00', senza=(4,), flag={66: 0x01}))
    c.giro()
    e.vero(('incontro', 'Conosci Gwenno a Britain.', '66') in righe(c), 'la riga «Conosci Gwenno a Britain.»')
    e.uguale((strofa_attiva(c) or {}).get('chiavi'), ['incontro:66'], 'senza bardo Gwenno conosciuta e\' un\'impresa')
    sito.scrivi(dos_con(ora='10:30', senza=(4,), flag={66: 0x01}, con=((66, 'Gwenno'),)))
    c.giro()
    e.vero(('compagnia', 'Gwenno si unisce alla compagnia.', '66') in righe(c), 'la riga «Gwenno si unisce»')
    e.uguale((strofa_attiva(c), file_canto(sito)[0]), (None, None),
             'con Gwenno bardo niente da cantare: ne\' l\'incontro ne\' l\'arrivo (strofa, file)')
    sito.scrivi(bivacco(dos_con(ora='20:00', senza=(4,), flag={66: 0x01}, con=((66, 'Gwenno'),))))
    c.giro()
    e.uguale(canti(c), [], 'il bivacco non canta')
    c.db.close()


@prova('F6.7')
def canto_strofe_composte(e):
    """Le strofe come le compone il cronista (collaudo del 14/10/2026, f67/col-cronista-dos/strofe_vive.py e
    modelli_reali.py; la prova esaustiva coi nomi veri e' f67/fix-cronista/strofe_tutte.py): ogni modello da solo e ogni
    coppia di tipi, coi nomi corti e coi piu' lunghi. Dopo un verso che chiude la frase («.», «!», «?») la maiuscola;
    nella quartina il secondo e il quarto verso non finiscono con la stessa parola (il portale e la nave non fanno piu'
    «vento» / «vento»); un titolo lungo va a capo fra le parole («Disinfestazione» non si spezza) e una parola piu' lunga
    di una riga si spezza in sillaba («"Seimilaquattro-» «cento"»)."""
    cb = C.CantoBivacco(None)          # strofa() non legge la cronaca
    tutti = [m[0] for lista in C.MODELLI_CANTO.values() for m in lista]
    corti = {'nome': 'Paws', 'arrivo': 'a Paws', 'accoglie': 'accoglie', 'titolo': 'Nel buio', 'oggetto': 'il Codex',
             'nemici': 'tre scheletri', 'cadono': 'Cadono', 'livello': 'quattro', 'mezzo': 'sulla nave'}
    lunghi = {'nome': 'il Santuario della Spiritualità', 'arrivo': 'al Santuario della Spiritualità',
              'accoglie': 'accoglie', 'titolo': "Oltre l'arcobaleno, oltre lo specchio",
              'oggetto': 'la Runa della Spiritualità', 'nemici': 'diciassette ratti giganti', 'cadono': 'Cadono',
              'livello': 'quattro', 'mezzo': 'sulla mongolfiera'}

    def impresa(tipo, posti, chiave='prova', gm=1):
        return {'tipo': tipo, 'chiave': '%s:%s' % (tipo, chiave), 'prio': 50, 'posti': posti, 'soggetti': [], 'gm': gm,
                'ordine': gm}
    minuscole, rime, trattini, scelti = [], [], [], []

    def guarda(s, cosa):
        v = s['versi']
        minuscole.extend('%s: «%s / %s»' % (cosa, a, b) for a, b in zip(v, v[1:])
                         if a[-1:] in ('.', '!', '?') and b[:1].islower())
        if len(v) == 4 and C.ultima_parola(v[1]) == C.ultima_parola(v[3]):
            rime.append('%s: %r' % (cosa, v))
        trattini.extend('%s: %r' % (cosa, s['righe']) for r in s['righe'] if r.endswith('-'))
    for tipo, lista in C.MODELLI_CANTO.items():
        for mod in lista:
            for posti in (corti, lunghi):
                s = cb.strofa(1, [impresa(tipo, posti)], {'modelli': [x for x in tutti if x != mod[0]]})
                if s['modelli'] == [mod[0]]:
                    scelti.append(mod[0])
                guarda(s, mod[0])
    tipi = list(C.MODELLI_CANTO)
    coppie = 0
    for t1 in tipi:
        for t2 in tipi:
            if t1 != t2:
                for posti in (corti, lunghi):
                    for chiave in ('a', 'b', 'c'):
                        guarda(cb.strofa(1, [impresa(t1, posti, chiave), impresa(t2, posti, chiave, 2)], {'modelli': []}),
                               '%s + %s' % (t1, t2))
                        coppie += 1
    e.uguale(sorted(set(tutti) - set(scelti)), [], 'ogni modello si puo\' cantare da solo')
    e.uguale(minuscole[:5], [], 'la maiuscola dopo un verso che chiude la frase (%d strofe sole, %d quartine)'
             % (len(scelti), coppie))
    e.uguale(rime[:5], [], 'nella quartina mai la stessa parola in rima')
    e.uguale(trattini[:5], [], 'nomi e titoli normali: nessun trattino')
    # i due titoli del collaudo, con la rotazione da ogni modello di partenza
    for chiave in 'abcdefgh':
        for titolo in ('Disinfestazione', 'Seimilaquattrocento'):
            s = cb.strofa(1, [impresa('traguardo', {'titolo': titolo}, chiave)], {'modelli': []})
            spezzate = [(a, b) for a, b in zip(s['righe'], s['righe'][1:] + ['']) if a.endswith('-')]
            if titolo == 'Disinfestazione':
                e.uguale(spezzate, [], '«%s» (%s) va a capo fra le parole: %r' % (titolo, chiave, s['righe']))
            else:
                e.vero(spezzate and all(a == '"Seimilaquattro-' and b.startswith('cento"') for a, b in spezzate),
                       '«%s» (%s) si spezza in sillaba: %r' % (titolo, chiave, s['righe']))
                e.vero(all(len(r) <= 17 for r in s['righe']), 'e le righe stanno in 17: %r' % s['righe'])
    e.uguale(C.a_capo('"Disinfestazione":', sillabe=True), ['"Disinfestazio-', 'ne":'],
             'a_capo(sillabe): mai i soli segni dopo il trattino')
    e.uguale(C.a_capo('"Seimilaquattrocento"'), ['"Seimilaquattroc-', 'ento"'],
             'a_capo() di sempre (il diario in gioco) non cambia')
