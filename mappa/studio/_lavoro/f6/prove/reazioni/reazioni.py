"""Le reazioni della F6 assemblate davvero: listati modificati (in scratch), rilettura u6conv,
misura dei byte (italiano e inglese), controllo qa.py delle traduzioni.
Non scrive nulla nel progetto: i listati finiscono in scratch/listati/."""
import os, sys, json
sys.path.insert(0, '/data/claude/ultima6/tools')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import u6it, u6conv, u6po, qa
from misura import costruisci

QUI = os.path.dirname(os.path.abspath(__file__))
SRC = '/data/claude/ultima6/src/converse/'
MOD = '/data/claude/ultima6/mod/converse/'

def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')

R = {}   # id -> (sid, npc, bit, cond, en, it)
def r(rid, sid, bit, cond, en, it):
    R[rid] = dict(sid=sid, bit=bit, cond=cond, en=en, it=it)

OBJ = lambda o: 'd3:%d d3:0 OBJINPARTY d4:32769 NE' % o
R01C = (OBJ(242) + ' d3:13 d3:6 FLAG LAND ' + OBJ(244) + ' LAND ' + OBJ(245) + ' LAND d3:64 d3:6 FLAG LAND '
        + OBJ(247) + ' d3:76 d3:4 FLAG LOR LAND ' + OBJ(248) + ' LAND ' + OBJ(249) + ' LAND')

# ---------------------------------------------------------------- lotto R1
r('R01', 'A005_Lord_British', 1, R01C,
  '"All eight runes of virtue, found again! Not since thy first quest have they answered to a single hand. Britannia hath not forgotten."*\n\n',
  '"Tutte e otto le rune delle virtù, ritrovate! Dalla vostra prima impresa non avevano più risposto a una sola mano. Britannia non ha dimenticato."*\n\n')
r('R02', 'A005_Lord_British', 2, '21 VAR',
  '"I am told thou canst now speak the tongue of the gargoyles. Learn what thou canst of them: we know so little of our foe."*\n\n',
  '"Mi dicono che ora sapete parlare la lingua dei gargoyle. Imparate da loro quanto potete: sappiamo così poco del nostro nemico."*\n\n')
r('R03', 'A005_Lord_British', 3, '20 VAR d3:40 LT',
  '"Troubling tales of thy deeds have reached this court. The people look to the Avatar: give them no cause to doubt."*\n\n',
  '"A questa corte giungono voci inquietanti sulle vostre azioni. Il popolo guarda all\'Avatar: non dategli motivo di dubitare."*\n\n')
r('R04', 'A007_Geoffrey', 1, 'd3:193 0 FLAG',
  '"$P! Word hath come that thou hast prayed at the altar of Compassion, under the very noses of the gargoyles. Ten of my best men could not do as much."*\n\n"The survivors at Cove will be glad to hear of it."\n',
  '"$P! Mi giunge notizia che avete pregato all\'altare della Compassione, sotto il naso dei gargoyle. Dieci dei miei uomini migliori non ci sono riusciti."*\n\n"I superstiti di Cove saranno lieti di saperlo."\n')
r('R05', 'A007_Geoffrey', 2, 'd3:164 INPARTY',
  'At the sight of Beh Lem his hand flies to his sword.*\n\n"A gargoyle?! At thy side?" Slowly he lowers his hand. "If he walks with thee, $P, I shall trust thy judgment. But my guards will watch him."\n',
  'Alla vista di Beh Lem porta di scatto la mano alla spada.*\n\n"Un gargoyle?! Al vostro fianco?" Abbassa piano la mano. "Se cammina con voi, $P, mi fiderò del vostro giudizio. Ma le mie guardie lo terranno d\'occhio."\n')
r('R06', 'A007_Geoffrey', 3, '20 VAR d3:20 LT',
  '"$P, reports reach me from the towns of deeds unworthy of the Avatar\'s company. I pray they are false."\n',
  '"$P, dalle città mi giungono notizie di azioni indegne della compagnia dell\'Avatar. Prego che siano false."\n')
r('R07', 'A006_Nystul', 1, 'd3:33 d3:7 FLAG',
  '"Mariah hath sent word that thou didst bring her the book. If any can unravel that strange tongue, \'tis she."\n*\n"There is naught else I can help thee with at this time."\n',
  '"Mariah mi ha fatto sapere che le avete portato il libro. Se qualcuno può sciogliere quella lingua misteriosa, è lei."\n*\n"Per ora non c\'è altro in cui possa aiutarvi."\n')
r('R08', 'A033_Mariah', 1, '21 VAR',
  'She looks up from her books, her eyes shining.*\n\n"Is it true? Thou canst speak the gargoyles\' tongue? I would give a year in the library for a single lesson!"*\n\n',
  'Alza gli occhi dai libri, raggiante.*\n\n"Dunque è vero? Sapete parlare la lingua dei gargoyle? Darei un anno di biblioteca per una sola lezione!"*\n\n')
r('R09', 'A015_Anya', 6, 'd3:13 d3:6 FLAG d3:13 d3:5 FLAG d3:0 EQ LAND',
  '"Ariana tells me she lent thee her rune. She hath talked of naught else since: her rune, in the hands of the Avatar!"*\n\n',
  '"Ariana mi ha detto di avervi prestato la sua runa. Da allora non parla d\'altro: la sua runa, nelle mani dell\'Avatar!"*\n\n')
r('R10', 'A015_Anya', 6, 'd3:13 d3:6 FLAG d3:13 d3:5 FLAG LAND',
  'Her smile fades when she sees you.*\n\n"Ariana says thou didst tell her I had given thee leave to borrow her rune. I gave no such leave, $G."*\n\n"I had thought honesty mattered more to thee."',
  'Il suo sorriso si spegne quando vi vede.*\n\n"Ariana dice che le avete raccontato che vi avevo dato il permesso di prendere la runa. Io non ve l\'ho mai dato, $G."*\n\n"Credevo che l\'onestà vi stesse più a cuore."')
r('R11', 'A025_Cullen', 1, 'd3:9 INPARTY',
  '\n\nHe spots Sherry and freezes.*\n\n"A mouse? In my bakery?!" He peers closer. "Wait... is that not Lord British\'s little friend?"*\n\n"Well, just this once. But she keeps her whiskers out of my dough!"',
  '\n\nVede Sherry e resta di sasso.*\n\n"Un topo? Nel mio forno?!" Guarda meglio. "Un momento... non è la piccola amica di Lord British?"*\n\n"E va bene, per stavolta. Ma che tenga i baffi lontani dal mio impasto!"')
r('R12', 'A044_Nomaan', 1, OBJ(244),
  '\n\nHis eyes widen. "The Rune of Valour! The very one the rat ran off with!"*\n\n"How didst thou... no, say nothing. I\'ll make up a finer tale myself. Keep it, $G: \'tis in worthier hands now."',
  '\n\nSpalanca gli occhi. "La Runa del Valore! Proprio quella che si portò via il ratto!"*\n\n"Come avete fatto... no, non ditemi niente: una storia più bella me la invento da me. Tenetela, $G: ora è in mani più degne."')
r('R13', 'A059_Lenora', 2, OBJ(245),
  '\n\n"I see the Rune of Justice is found at last. I shall not ask how thou didst find it, Avatar. Some things the Hall of Justice is better off not knowing."',
  '\n\n"Vedo che la Runa della Giustizia è stata ritrovata, finalmente. Non vi chiederò come l\'abbiate trovata, Avatar: ci sono cose che la Sala della Giustizia fa meglio a non sapere."')
r('R14', 'A060_Boskin', 2, OBJ(245),
  '\n\nHe grins through the bars. "So you found it under the plant! Did ya spit on \'Er Ladyship for me?"',
  '\n\nSogghigna dietro le sbarre. "Allora l\'avete trovata, sotto la pianta! E a Sua Signoria, ci avete sputato in faccia per me?"')
r('R15', 'A066_Gwenno', 1, 'd3:64 d3:6 FLAG',
  '\n\n"Selganor tells me you\'re a full member of the guild now! So you learned \'Stones\' after all. Iolo will be unbearable about it."',
  '\n\n"Selganor mi ha detto che ora fate parte della gilda a pieno titolo! Allora l\'avete imparata, \'Pietre\'. Iolo non la smetterà più di vantarsene."')
r('R16', 'A094_Conor', 1, OBJ(249),
  '\n\nHe looks a little embarrassed.*\n\n"Lord Antonio tells me you gave him my name, as the humblest man in town. I am sure there are many here humbler than I."',
  '\n\nSembra un po\' imbarazzato.*\n\n"Lord Antonio mi ha detto che gli avete fatto il mio nome, come dell\'uomo più umile del paese. Sono certo che qui ce ne sono tanti più umili di me."')
r('R17', 'A089_Marney', 1, OBJ(248),
  '\nShe sees the rune and her hand flies to her mouth.*\n\n"In my own hope chest, all this time! Father hid it where only love would look."\n',
  '\nVede la runa e si porta una mano alla bocca.*\n\n"Nella mia cassa del corredo, per tutto questo tempo! Mio padre l\'aveva nascosta dove l\'avrebbe cercata solo l\'amore."\n')
r('R31', 'A039_Aganar', 1, OBJ(242),
  '\n\nHis eyes fall upon the Rune of Honesty, and for a long moment he says nothing.*\n\n"I gave that stone into Beyvin\'s keeping. He would never have parted with it while he lived."*\n\n"So he is gone, and I never knew. Rest well, old friend. Keep it safe, Avatar: \'tis what he would have wanted."',
  '\n\nIl suo sguardo cade sulla Runa dell\'Onestà, e per un lungo momento non dice nulla.*\n\n"Quella pietra l\'avevo affidata a Beyvin. Finché era vivo, non se ne sarebbe mai separato."*\n\n"Dunque se n\'è andato, e io non ne sapevo niente. Riposa in pace, vecchio amico. Custoditela bene, Avatar: è quello che lui avrebbe voluto."')
r('R32', 'B025_Gertan', 1, 'd3:193 0 FLAG',
  '\n\nHe raises himself painfully on one elbow.*\n\n"Word hath come that thou hast prayed at the altar of Compassion, where my men fell. Would that I could have stood beside thee!"',
  '\n\nSi solleva a fatica su un gomito.*\n\n"Mi dicono che avete pregato all\'altare della Compassione, là dove sono caduti i miei uomini. Avessi potuto essere al vostro fianco!"')

# ---------------------------------------------------------------- lotto R2
r('R18', 'A089_Marney', 2, 'd3:91 d3:5 FLAG',
  '\nYou tell her of her father\'s last words: he is at peace, and he asked you to watch over her.*\n\nShe is quiet for a long moment.*\n\n"They say it was Michael. Michael, who smiled at me so..." She wipes her eyes.*\n\n"Last night I dreamt of father, mending his nets and humming. Thank you, $G."\n',
  '\nLe riferite le ultime parole di suo padre: ha trovato pace, e vi ha chiesto di vegliare su di lei.*\n\nResta a lungo in silenzio.*\n\n"Dicono che sia stato Michael. Michael, che mi sorrideva così..." Si asciuga gli occhi.*\n\n"Stanotte ho sognato mio padre: rammendava le reti e canticchiava. Grazie, $G."\n')
r('R19', 'A085_Marta', 1, 'd3:91 d3:5 FLAG',
  '\n"Have you heard? No more lanterns going out, no more chill in the dining room. I slept the whole night through!"*\n\n"Perhaps we needn\'t move after all."\n',
  '\n"Avete saputo? Niente più lanterne che si spengono, niente più gelo in sala da pranzo. Ho dormito tutta la notte!"*\n\n"Forse non dovremo trasferirci, dopotutto."\n')
r('R20', 'A083_Gideon', 1, 'd3:91 d3:5 FLAG',
  '\n"So it was old Quen that Marta saw, wandering about. And now he\'s gone to his rest." He raises his mug. "To you, Quen, old mate."\n',
  '\n"Dunque era il vecchio Quen, quello che Marta ha visto aggirarsi qui. E ora riposa." Alza il boccale. "Alla tua, Quen, vecchio amico."\n')
r('R21', 'A086_Yorl', 1, 'd3:90 d3:5 FLAG',
  '\nHe grips his hook until his knuckles go white.*\n\n"Michael. I never liked how he looked at the girl. I said we needed a better witness... turns out Quen was the best one."\n',
  '\nStringe il gancio finché le nocche diventano bianche.*\n\n"Michael. Non mi è mai piaciuto come guardava la ragazza. Lo dicevo che ci voleva un testimone migliore... alla fine il migliore era Quen stesso."\n')
r('R22', 'A082_Trenton', 1, 'd3:90 d3:5 FLAG',
  '\n"I hear it was never gargoyles at all." His smile wilts further.*\n\n"I had half the town searching for them, while the murderer walked our streets. Skara Brae is in your debt."\n',
  '\n"Ho saputo che i gargoyle non c\'entravano affatto." Il suo sorriso appassisce ancora di più.*\n\n"Ho mandato mezzo paese a cercarli, mentre l\'assassino passeggiava per le nostre strade. Skara Brae vi è debitrice."\n')
r('R23', 'A084_Stivius', 1, 'd3:90 d3:5 FLAG',
  '\n"Yeah. Ok. Yeah." He will not meet your eyes.*\n\n"That night... I\'d had a few. I said gargoyles \'cause everybody said gargoyles. Yeah."\n',
  '\n"Sì. Ok. Sì." Non riesce a guardarvi negli occhi.*\n\n"Quella notte... avevo bevuto un po\'. Ho detto gargoyle perché tutti dicevano gargoyle. Sì."\n')

# ---------------------------------------------------------------- lotto R3
r('R24', 'A002_Dupre', 1, 'd3:164 INPARTY',
  '\n\n"Just so you know, I sleep with one eye open while our gargoyle friend is around."*\n\n"...Though I\'ll admit he carries his share of the load."',
  '\n\n"Giusto perché lo sappiate: finché c\'è il nostro amico gargoyle, dormo con un occhio aperto."*\n\n"...Anche se, lo ammetto, porta la sua parte di bagagli."')
r('R25', 'A004_Iolo', 1, '21 VAR',
  '\n\n"You know, I\'ve been trying to set some of their words to music. Gargish has a fine rhythm to it, if you don\'t mind the growling."',
  '\n\n"Sapete, sto provando a mettere in musica qualche parola della loro lingua. Il gargoyle ha un bel ritmo, se non vi danno fastidio i ringhi."')
r('R26', 'A003_Shamino', 1, 'd3:201 0 FLAG',
  '\n\n"You\'ve spoken with a wisp? I\'ve walked Spiritwood half my life and never heard one say a word. What do they sound like?"',
  '\n\n"Avete parlato con un fuoco fatuo? Ho passato metà della vita a Spiritwood e non ne ho mai sentito uno dire una parola. Che voce hanno?"')
r('R27', 'A002_Dupre', 2, '20 VAR d3:40 LT',
  '\n\n"I don\'t like the way folk have been looking at us lately. Whatever we\'ve been doing, maybe we should stop."',
  '\n\n"Non mi piace come ci guarda la gente, ultimamente. Qualunque cosa stiamo facendo, forse dovremmo smettere."')
r('R28', 'A004_Iolo', 2, '20 VAR d3:40 LT',
  '\n\n"I heard a minstrel in the last town singing about us, and it was not a flattering song. That has never happened to me before."',
  '\n\n"Nell\'ultima città ho sentito un menestrello cantare di noi, e non era una canzone lusinghiera. Non mi era mai capitato."')
r('R29', 'A003_Shamino', 2, '20 VAR d3:40 LT',
  '\n\n"The beasts of the forest shy away from us now. They know, my friend, even when we pretend not to."',
  '\n\n"Ora le bestie della foresta ci evitano. Loro capiscono, amico mio, anche quando noi facciamo finta di niente."')
r('R30', 'A010_Chuckles', 1, '20 VAR d3:20 LT',
  '\n\n"Ho eyo he hum, your halo\'s gone glum! Your virtue\'s in the bin, and the scoundrels all grin!"',
  '\n\n"Ehi oh, trallallà, l\'aureola se ne va! La virtù è andata a fondo, e ride il furfante giocondo!"')
r('R33', 'A010_Chuckles', 2, 'd3:132 0 FLAG',
  '\n\n"Ho eyo he hum, so the horse has spoken! Was the clue worth all the boots you\'ve broken?"*\n\nHe doubles over, helpless with laughter.',
  '\n\n"Ehi oh, trallallà, il cavallo ha parlato! Valeva gli stivali che avete consumato?"*\n\nSi piega in due dalle risate.')

def blk(rid, end=None, wait=False, sempre=False):
    x = R[rid]
    cond = x['cond'] if sempre else '%s d3:235 d3:%d FLAG d3:0 EQ LAND' % (x['cond'], x['bit'])
    s = '    IF %s EVAL\n' % cond
    if wait:
        s += '    WAIT\n'
    s += '    TEXT "%s"\n    SETF d3:235 EVAL d3:%d EVAL\n' % (esc(x['en']), x['bit'])
    if end:
        s += '    %s\n' % end
    return s + '    ENDIF\n'

def spegni(soglia, bit):
    return '    IF 20 VAR d3:%d GE EVAL\n    CLEARF d3:235 EVAL d3:%d EVAL\n    ENDIF\n' % (soglia, bit)

# modifiche: (riga, atteso, 'dopo'|'sostituisci', testo); righe dell'originale (o del mod di oggi)
SPEC = {
 'A005_Lord_British': [(97, 'L008:', 'dopo', spegni(40, 3) + blk('R01', 'JUMP L900') + blk('R02', 'JUMP L900') + blk('R03') + 'L900:\n')],
 'A007_Geoffrey': [(38, 'L001:', 'dopo', spegni(20, 3) + blk('R04', 'BYE') + blk('R05', 'BYE') + blk('R06', 'BYE'))],
 'A006_Nystul': [(64, 'L001:', 'dopo', blk('R07', 'BYE', sempre=True))],
 'A033_Mariah': [(7, 'ENDIF', 'dopo', blk('R08'))],
 'A015_Anya': [(16, 'L000:', 'dopo', blk('R10', 'JUMP L002') + blk('R09'))],
 'A025_Cullen': [(32, 'TEXT "\\n\\nAs he shakes your hand enthusiastically, clouds of flour fly off his clothes."', 'dopo', blk('R11', wait=True))],
 'A044_Nomaan': [(23, 'ENDIF', 'dopo', 'L900:\n' + blk('R12', wait=True) + '    JUMP L001\n'),
                 (22, 'JUMP L001', 'sostituisci', '    JUMP L900\n'), (16, 'JUMP L001', 'sostituisci', '    JUMP L900\n')],
 'A059_Lenora': [(20, 'ENDIF', 'dopo', blk('R13', wait=True))],
 'A060_Boskin': [(38, 'ENDIF', 'dopo', blk('R14', wait=True))],
 'A066_Gwenno': [(10, 'ENDIF', 'dopo', blk('R15', wait=True))],
 'A094_Conor': [(14, 'TEXT "\\"Hello, $P. It\'s good to see you again.\\""', 'dopo', 'L900:\n' + blk('R16', wait=True)),
                (12, 'JUMP L001', 'sostituisci', '    JUMP L900\n')],
 'A089_Marney': [(19, 'L001:', 'dopo', blk('R17', 'JUMP L900') + blk('R18') + 'L900:\n')],
 'A039_Aganar': [(14, 'ENDIF', 'dopo', blk('R31', wait=True))],
 'B025_Gertan': [(16, 'TEXT "\\"Tis good to see thee again, $P.\\""', 'dopo', 'L900:\n' + blk('R32', wait=True)),
                 (14, 'JUMP L001', 'sostituisci', '    JUMP L900\n')],
 'A085_Marta': [(18, 'L001:', 'dopo', blk('R19'))],
 'A083_Gideon': [(22, 'TEXT "\\n\\n\\"Of course it is! Welcome back, traveler.\\"\\n"', 'dopo', 'L900:\n' + blk('R20', wait=True)),
                 (18, 'JUMP L001', 'sostituisci', '    JUMP L900\n')],
 'A086_Yorl': [(23, 'L001:', 'dopo', blk('R21'))],
 'A082_Trenton': [(13, None, 'dopo', 'L900:\n' + blk('R22', wait=True)), (11, 'JUMP L001', 'sostituisci', '    JUMP L900\n')],
 'A084_Stivius': [(22, 'TEXT "\\n\\"What can I do you for?\\"\\n"', 'dopo', 'L900:\n' + blk('R23', wait=True)),
                  (20, 'JUMP L002', 'sostituisci', '    JUMP L900\n')],
 'A002_Dupre': [(6, 'TEXT "\\"Yes, $P?\\""', 'dopo', spegni(40, 2) + blk('R24', 'JUMP L000', wait=True) + blk('R27', wait=True))],
 'A004_Iolo': [(6, None, 'dopo', spegni(40, 2) + blk('R25', 'JUMP L000', wait=True) + blk('R28', wait=True))],
 'A003_Shamino': [(5, 'TEXT "\\"Yes, my friend?\\""', 'dopo', spegni(40, 2) + blk('R26', 'JUMP L000', wait=True) + blk('R29', wait=True))],
 'A010_Chuckles': [(5, None, 'dopo', spegni(20, 1) + blk('R33', 'JUMP L000', wait=True) + blk('R30', wait=True))],
}
LOTTO = {'R1': ['R01', 'R02', 'R03', 'R04', 'R05', 'R06', 'R07', 'R08', 'R09', 'R10', 'R11', 'R12', 'R13', 'R15', 'R16', 'R17', 'R31'],
         'R1 facoltative': ['R14', 'R32'],
         'R2': ['R18', 'R19', 'R20', 'R21', 'R22'], 'R2 facoltative': ['R23'],
         'R3': ['R24', 'R25', 'R26', 'R27', 'R28', 'R29', 'R30', 'R33']}

def base(sid):
    p = MOD + sid + '.u6s'
    return open(p if os.path.exists(p) else SRC + sid + '.u6s', encoding='latin-1').read()

def applica(sid):
    righe = base(sid).split('\n')
    for n, atteso, modo, testo in sorted(SPEC[sid], key=lambda e: -e[0]):
        if atteso is not None:
            assert righe[n - 1].strip() == atteso, (sid, n, righe[n - 1])
        nuove = testo.rstrip('\n').split('\n')
        if modo == 'dopo':
            righe[n:n] = nuove
        else:
            righe[n - 1:n] = nuove
    return '\n'.join(righe)

if __name__ == '__main__':
    os.makedirs(os.path.join(QUI, 'listati'), exist_ok=True)
    over, extra = {}, {}
    for sid in SPEC:
        t = applica(sid)
        over[sid] = t
        open(os.path.join(QUI, 'listati', sid + '.u6s'), 'w', encoding='latin-1').write(t)
    for rid, x in R.items():
        extra[(x['sid'], x['en'])] = x['it']
    oggi = json.load(open(os.path.join(QUI, 'oggi.json')))
    dopo = costruisci(over, extra, solo=set(SPEC))
    # byte di ciascuna reazione: il listato con quella sola tolta (stessa struttura, testo vuoto) non si
    # misura facilmente; misuriamo per PNG
    righe = []
    for sid in SPEC:
        a, e = dopo[sid][0], dopo[sid][1]
        righe.append((sid, oggi[sid][0], a, a - oggi[sid][0], 10239 - a, oggi[sid][1], e))
    righe.sort(key=lambda x: -x[2])
    tot = 0
    for x in righe:
        tot += x[3]
        print('%-20s oggi %5d  dopo %5d  (+%4d)  margine %5d   inglese %5d -> %5d' % x)
    print('totale italiano +%d byte' % tot)
    # controllo qa.py sulle sole voci nuove
    ent = {(x['sid'], x['en']): u6po.Entry(x['sid'], x['en'], x['it']) for x in R.values()}
    err, warn = qa.check(ent)
    print('qa.py: %d errori, %d avvisi' % (len(err), len(warn)))
    for m in err + warn:
        print('  ', m)
    # byte per reazione: testo italiano + involucro
    for rid in sorted(R):
        x = R[rid]
        print(rid, x['sid'], 'testo it %d byte, en %d' % (len(u6it.encode(x['it'], u6it.load_charset(), rid)), len(x['en'])))
    json.dump({rid: dict(x) for rid, x in R.items()}, open(os.path.join(QUI, 'reazioni.json'), 'w'), ensure_ascii=False, indent=1)
