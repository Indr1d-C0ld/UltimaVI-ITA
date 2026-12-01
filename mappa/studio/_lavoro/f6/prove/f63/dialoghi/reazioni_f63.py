#!/usr/bin/env python3
"""F6.3, lotti R2 e R3 del «mondo si accorge di te» (PROGETTO_F6.md par. 3.3 e roadmap F6.3; D12-D19, tutte (a); D14 a):
le reazioni di Skara Brae dopo Quenton (R18-R23, con la facoltativa R23 di Stivius) e dei compagni e di Chuckles
(R24-R30, R33; R26 di Shamino dopo la prova DOS dello slot 201, prova_r26.txt qui accanto), innestate sui listati di
OGGI.

Nato da f6/prove/f62/dialoghi/reazioni_f62.py, con lo stesso schema (tools/README.md, voce F6.2):
  - la base giusta: il listato di mod/converse com'era prima della F6.3 (copia in f6/prima_f63/mod/converse) dove c'e'
    (Marney, A089, della F6.2: R17 e la variante a «rune»), altrimenti quello di src/converse;
  - un blocco per reazione: IF condizione + bit «gia' detto» spento, testo, SETF; al piu' una per conversazione
    (i blocchi saltano oltre gli altri), le imprese prima del karma; niente parole chiave nuove, karma od oggetti;
  - il bit del karma che si rispegne dieci punti sopra la soglia (D14 a: a 50 per i compagni, a 30 per Chuckles);
  - le battute della ricerca (f6/reazioni.md:571-610) con la sola correzione della revisione che tocca i due lotti,
    R26 (f6/critica_fedelta.md:83-84; PROGETTO_F6.md par. 3.3, tabella);
  - le varianti dopo la reazione (D18 a, allargata nella F6.2): le risposte dello stesso PNG che subito dopo la
    reazione la smentirebbero (il gargoyle assassino, il fantasma che non c'e', Michael bel giovane da evitare) hanno
    una variante dietro il bit «gia' detto», davanti al TEXT originale, col salto al ciclo dell'originale; le @parole
    sono quelle che l'originale gia' evidenzia in quella risposta, o un sottoinsieme;
  - il commento in testa a ogni listato.

    python3 reazioni_f63.py                 scrive i listati in SCRATCH/listati_f63 e l'elenco, non tocca mod/
    python3 reazioni_f63.py --scrivi        scrive i listati in mod/converse (solo se la base non e' cambiata)
    python3 reazioni_f63.py --elenco        scrive solo elenco.json qui accanto

L'elenco (elenco.json) ha tutte le reazioni R1+R2+R3: quelle del lotto R1 prese da f6/prove/f62/dialoghi/elenco.json,
le altre da qui. Le traduzioni al «voi» (T) le usa po_f63.py.
"""
import json
import os
import sys

ROOT = '/data/claude/ultima6'
SRC = os.path.join(ROOT, 'src', 'converse')
MOD = os.path.join(ROOT, 'mod', 'converse')
PRIMA = os.path.join(ROOT, 'mappa/studio/_lavoro/f6/prima_f63/mod/converse')
QUI = os.path.dirname(os.path.abspath(__file__))
ELENCO_F62 = os.path.join(QUI, '..', '..', 'f62', 'dialoghi', 'elenco.json')
SCRATCH = os.environ.get('SCRATCH', '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f63/dialoghi')


def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')


R = {}


def r(rid, sid, npc, png, bit, cond, cond_it, en, it, fonte, impresa, lotto):
    R[rid] = dict(id=rid, listato=sid, npc=npc, png=png, bit=bit, cond=cond, condizione=cond_it, en=en, it=it,
                  fonte=fonte, impresa=impresa, lotto=lotto)


# ------------------------------------------------------------------ lotto R2, Skara Brae dopo Quenton (F3)
# Bit di mod/converse/A091_Quenton.u6s (5: pace trovata, SETF a :125, dopo il bit 5 di Michael) e di
# mod/converse/A090_Michael.u6s (5: affrontato, SETF a :133; il confronto finisce in un attacco, quindi le battute
# valgono con Michael vivo o morto, f6/reazioni.md:424-425).
r('R18', 'A089_Marney', 89, 'Marney', 2, 'd3:91 d3:5 FLAG', 'bit 5 di Quenton (91): il fantasma ha trovato pace',
  '\nYou tell her of her father\'s last words: he is at peace, and he asked you to watch over her.*\n\nShe is quiet for a long moment.*\n\n"They say it was Michael. Michael, who smiled at me so..." She wipes her eyes.*\n\n"Last night I dreamt of father, mending his nets and humming. Thank you, $G."\n',
  '\nLe riferite le ultime parole di suo padre: ha trovato pace, e vi ha chiesto di vegliare su di lei.*\n\nResta a lungo in silenzio.*\n\n"Dicono che sia stato Michael. Michael, che mi sorrideva così..." Si asciuga gli occhi.*\n\n"Stanotte ho sognato mio padre: rammendava le reti e canticchiava. Grazie, $G."\n',
  'f6/reazioni.md:573-577; mod/converse/A091_Quenton.u6s:124 ("Watch over my Marney", tradotto "Vegliate sulla mia '
  'Marney"); src/converse/A089_Marney.u6s:144-150 (Michael)', 'fantasma_quenton/pace', 'R2')
r('R19', 'A085_Marta', 85, 'Marta', 1, 'd3:91 d3:5 FLAG', 'bit 5 di Quenton (91): il fantasma ha trovato pace',
  '\n"Have you heard? No more lanterns going out, no more chill in the dining room. I slept the whole night through!"*\n\n"Perhaps we needn\'t move after all."\n',
  '\n"Avete saputo? Niente più lanterne che si spengono, niente più gelo in sala da pranzo. Ho dormito tutta la notte!"*\n\n"Forse non dovremo trasferirci, dopotutto."\n',
  'f6/reazioni.md:578-579; src/converse/A083_Gideon.u6s:84-86 (le lanterne e la sala da pranzo); '
  'src/converse/A085_Marta.u6s:63-65, 79-81', 'fantasma_quenton/pace', 'R2')
r('R20', 'A083_Gideon', 83, 'Gideon', 1, 'd3:91 d3:5 FLAG', 'bit 5 di Quenton (91): il fantasma ha trovato pace',
  '\n"So it was old Quen that Marta saw, wandering about. And now he\'s gone to his rest." He raises his mug. "To you, Quen, old mate."\n',
  '\n"Dunque era il vecchio Quen, quello che Marta ha visto aggirarsi qui. E ora riposa." Alza il boccale. "Alla tua, Quen, vecchio amico."\n',
  'f6/reazioni.md:580-581; src/converse/A083_Gideon.u6s:120-130 (Quen, «old mate»)', 'fantasma_quenton/pace', 'R2')
# R21: la ricerca diceva "He grips his hook" / "Stringe il gancio". Il collaudo DOS della F6.3 (f6/prove/f63/col-dos,
# partita sv) l'ha trovato fuori posto: nel saluto del ritorno (src/converse/A086_Yorl.u6s:16-18) Yorl ha appena
# infilato il gancio nella tasca del grembiule e porge la mano; al primo incontro (:10) il gancio non c'e'. Ora stringe
# i pugni, che vale nei due saluti; tirarlo fuori di nuovo no, perche' a "stiv" (:115, e la variante qui sotto) Yorl
# "tira fuori di tasca un grosso gancio" nella stessa conversazione. Battuta dell'elenco deciso: da far approvare.
r('R21', 'A086_Yorl', 86, 'Yorl', 1, 'd3:90 d3:5 FLAG', 'bit 5 di Michael (90): l\'Avatar l\'ha affrontato',
  '\nHe clenches his fists until his knuckles go white.*\n\n"Michael. I never liked how he looked at the girl. I said we needed a better witness... turns out Quen was the best one."\n',
  '\nStringe i pugni finché le nocche diventano bianche.*\n\n"Michael. Non mi è mai piaciuto come guardava la ragazza. Lo dicevo che ci voleva un testimone migliore... alla fine il migliore era Quen stesso."\n',
  'f6/reazioni.md:582-583 (i pugni al posto del gancio dopo il collaudo originale: f6/prove/f63/col-dos/schermate/sv/'
  'v5_yorl_tutto.png); src/converse/A086_Yorl.u6s:115-123 (il testimone)', 'fantasma_quenton/confronto', 'R2')
r('R22', 'A082_Trenton', 82, 'Trenton', 1, 'd3:90 d3:5 FLAG', 'bit 5 di Michael (90): l\'Avatar l\'ha affrontato',
  '\n"I hear it was never gargoyles at all." His smile wilts further.*\n\n"I had half the town searching for them, while the murderer walked our streets. Skara Brae is in your debt."\n',
  '\n"Ho saputo che i gargoyle non c\'entravano affatto." Il suo sorriso appassisce ancora di più.*\n\n"Ho mandato mezzo paese a cercarli, mentre l\'assassino passeggiava per le nostre strade. Skara Brae vi è debitrice."\n',
  'f6/reazioni.md:584-586; src/converse/A082_Trenton.u6s:3 (il sorriso appassito); '
  'src/converse/A089_Marney.u6s:138-142 (cercava i gargoyle)', 'fantasma_quenton/confronto', 'R2')
r('R23', 'A084_Stivius', 84, 'Stivius', 1, 'd3:90 d3:5 FLAG', 'bit 5 di Michael (90): l\'Avatar l\'ha affrontato',
  '\n"Yeah. Ok. Yeah." He will not meet your eyes.*\n\n"That night... I\'d had a few. I said gargoyles \'cause everybody said gargoyles. Yeah."\n',
  '\n"Sì. Ok. Sì." Non riesce a guardarvi negli occhi.*\n\n"Quella notte... avevo bevuto un po\'. Ho detto gargoyle perché tutti dicevano gargoyle. Sì."\n',
  'f6/reazioni.md:587-590; src/converse/A083_Gideon.u6s:118 («sampled too much of his own wares»); '
  'traduzione/dialoghi.po, A084_Stivius ("Sì. Ok. Sì.")', 'fantasma_quenton/confronto', 'R2')
# ------------------------------------------------------------------ lotto R3, i compagni (solo se interrogati) e Chuckles
r('R24', 'A002_Dupre', 2, 'Dupre', 1, 'd3:164 INPARTY', 'Beh Lem (164) nella compagnia',
  '\n\n"Just so you know, I sleep with one eye open while our gargoyle friend is around."*\n\n"...Though I\'ll admit he carries his share of the load."',
  '\n\n"Giusto perché lo sappiate: finché c\'è il nostro amico gargoyle, dormo con un occhio aperto."*\n\n"...Anche se, lo ammetto, porta la sua parte del carico."',
  'f6/reazioni.md:595-596; src/converse/A002_Dupre.u6s:38-40 (i gargoyle, «the toughest threat»)', 'terra_gargoyle/beh_lem', 'R3')
r('R25', 'A004_Iolo', 4, 'Iolo', 1, '21 VAR', 'l\'Avatar sa il gargoyle (variabile 21; nell'originale OBJLIST 0x1c4f)',
  '\n\n"You know, I\'ve been trying to set some of their words to music. Gargish has a fine rhythm to it, if you don\'t mind the growling."',
  '\n\n"Sapete, sto provando a mettere in musica qualche parola della loro lingua. Il gargoyle ha un bel ritmo, se non vi danno fastidio i ringhi."',
  'f6/reazioni.md:597-598; src/converse/A004_Iolo.u6s:39-42 (il bardo); traduzione/glossario.md («il gargoyle» per la '
  'lingua)', 'terra_gargoyle/lingua', 'R3')
r('R26', 'A003_Shamino', 3, 'Shamino', 1, 'd3:201 0 FLAG',
  'bit 0 del fuoco fatuo (201): l\'Avatar ha parlato con un fuoco fatuo (src/converse/B102_Wisp.u6s:12; slot fisso, '
  'provato nell'originale: prova_r26.txt)',
  '\n\n"So the wisps can speak! All my years in the woods, and I never heard one say a word. I\'ll not pass through Spiritwood the same way again."',
  '\n\n"Dunque i fuochi fatui parlano! Tanti anni nei boschi, e non ne avevo mai sentito uno dire una parola. Non attraverserò più Spiritwood con gli stessi occhi."',
  'f6/critica_fedelta.md:83-84; PROGETTO_F6.md par. 3.3, tabella (R26); src/converse/A003_Shamino.u6s:24, 28, 53-55',
  'fuochi_fatui', 'R3')
r('R27', 'A002_Dupre', 2, 'Dupre', 2, '20 VAR d3:40 LT', 'karma sotto 40; il bit si rispegne col karma a 50 o piu\'',
  '\n\n"I don\'t like the way folk have been looking at us lately. Whatever we\'ve been doing, maybe we should stop."',
  '\n\n"Non mi piace come ci guarda la gente, ultimamente. Qualunque cosa stiamo facendo, forse dovremmo smettere."',
  'f6/reazioni.md:601-602; D14 a (PROGETTO_F6.md par. 3.3, «Il karma basso»)', 'karma', 'R3')
r('R28', 'A004_Iolo', 4, 'Iolo', 2, '20 VAR d3:40 LT', 'karma sotto 40; il bit si rispegne col karma a 50 o piu\'',
  '\n\n"I heard a minstrel in the last town singing about us, and it was not a flattering song. That has never happened to me before."',
  '\n\n"Nell\'ultima città ho sentito un menestrello cantare di noi, e non era una canzone lusinghiera. Non mi era mai capitato."',
  'f6/reazioni.md:603-604; D14 a', 'karma', 'R3')
r('R29', 'A003_Shamino', 3, 'Shamino', 2, '20 VAR d3:40 LT', 'karma sotto 40; il bit si rispegne col karma a 50 o piu\'',
  '\n\n"The beasts of the forest shy away from us now. They know, my friend, even when we pretend not to."',
  '\n\n"Ora le bestie della foresta ci evitano. Loro capiscono, amico mio, anche quando noi facciamo finta di niente."',
  'f6/reazioni.md:605-606; src/converse/A003_Shamino.u6s:28, 44 (le creature della foresta); D14 a', 'karma', 'R3')
r('R33', 'A010_Chuckles', 10, 'Chuckles', 2, 'd3:132 0 FLAG', 'bit 0 di Smith (132): l\'Avatar ha conosciuto il cavallo dell\'indizio',
  '\n\n"Ho eyo he hum, so the horse has spoken! Was the clue worth all the boots you\'ve broken?"*\n\nHe doubles over, helpless with laughter.',
  '\n\n"Ehi oh, trallallà, il cavallo ha parlato! Valeva gli stivali che avete consumato?"*\n\nSi piega in due dalle risate.',
  'f6/reazioni.md:465-466, 607-608; src/converse/B033_Smith.u6s:12; traduzione/dialoghi.po, A010_Chuckles ("Ehi oh, '
  'trallallà")', 'caccia_chuckles/smith', 'R3')
r('R30', 'A010_Chuckles', 10, 'Chuckles', 1, '20 VAR d3:20 LT', 'karma sotto 20; il bit si rispegne col karma a 30 o piu\'',
  '\n\n"Ho eyo he hum, your halo\'s gone glum! Your virtue\'s in the bin, and the scoundrels all grin!"',
  '\n\n"Ehi oh, trallallà, l\'aureola se ne va! La virtù è andata a fondo, e ride il furfante giocondo!"',
  'f6/reazioni.md:609-610; D14 a (il 20 e\' una nostra scelta, PROGETTO_F6.md par. 3.3)', 'karma', 'R3')

FACOLTATIVE = ('R23',)
SOGLIA_SPEGNI = {'R27': 50, 'R28': 50, 'R29': 50, 'R30': 30}

# Dopo la reazione (D18 a, allargata nella F6.2; tools/README.md, voce F6.2): le risposte dello stesso PNG che subito
# dopo la reazione la smentirebbero hanno una variante dietro il bit «gia' detto», davanti al TEXT originale, col salto
# al ciclo dell'originale (IF bit / TEXT / JUMP / ENDIF). Niente parole chiave nuove, karma od oggetti; le @parole sono
# quelle che l'originale gia' evidenzia in quella risposta, o un sottoinsieme (le altre parole chiave restano
# raggiungibili scrivendole). Restano com'erano le risposte che raccontano il passato senza smentire la reazione (Yorl
# a «they»: Gideon e Stivius gli dissero dei gargoyle; Trenton a «stra», «nigh»: il ruggito che nessuno senti').
#   (listato, riga della base, contenuto atteso, parole, reazione, ciclo, en, it)
DOPO = [
 # Marney dopo R18: Michael (src/converse/A089_Marney.u6s:144-150, ora mod :157-164) e la morte del padre (:118-127)
 ('A089_Marney', 119, 'ANSWER', 'murd,kill,die', 'R18', 'L002',
  'She rubs her nose with the knuckle of her hand.*\n\n"It was never the beasts. It was a man, and one I would have trusted."*\n\n"Father went out alone that night. Had @Yorl been with him..." She does not finish.\n',
  'Si strofina il naso con la nocca.*\n\n"Non sono mai state le bestie. E\' stato un uomo, uno di cui mi sarei fidata."*\n\n"Quella notte mio padre era uscito da solo. Se @Yorl fosse stato con lui..." Non finisce la frase.\n'),
 ('A089_Marney', 158, 'ANSWER', 'mich', 'R18', 'L002',
  'She looks down at her hands.*\n\n"I used to watch for him from my window. Yorl was right to keep me from him."\n',
  'Si guarda le mani.*\n\n"Lo aspettavo alla finestra. Yorl faceva bene a tenermi lontana da lui."\n'),
 # Marta dopo R19: la casa da lasciare (src/converse/A085_Marta.u6s:63-65) e il fantasma ancora in giro (:79-81)
 ('A085_Marta', 64, 'ANSWER', 'haun', 'R19', 'L002',
  '"I wanted to move from this house as soon as we could. Now that the nights are quiet... we shall see."\n',
  '"Volevo andarmene da questa casa il prima possibile. Ora che le notti sono tranquille... vedremo."\n'),
 ('A085_Marta', 80, 'ANSWER', 'ghos', 'R19', 'L002',
  '"It was the scariest thing I ever saw! But it has not come back, not once."\n',
  '"La cosa più spaventosa che abbia mai visto! Ma non è più tornato, nemmeno una volta."\n'),
 # Gideon dopo R20: «vorrei sapere che cosa ha visto» (src/converse/A083_Gideon.u6s:92-99)
 ('A083_Gideon', 93, 'ANSWER', 'ghos,dini,lant,spec,scre', 'R20', 'L001',
  '"My Marta doesn\'t spook that easy. After all, she\'s woke up next to me all these years."*\n\n"I nearly locked the @cupboard where we keep the wine. But it was old Quen she saw, rest his soul."\n',
  '"La mia Marta non si spaventa così facilmente. Dopotutto, si è svegliata accanto a me per tutti questi anni."*\n\n"Ho quasi chiuso a chiave la @credenza dove teniamo il vino. Ma era il vecchio Quen, quello che ha visto, pace all\'anima sua."\n'),
 # Yorl dopo R21: la diceria del fantasma (src/converse/A086_Yorl.u6s:87-94), Stivius e i gargoyle (:113-124),
 # Michael da evitare (:273-279)
 ('A086_Yorl', 88, 'ANSWER', 'tale', 'R21', 'L002',
  '"You know, \'bout @Marn\'s pa haunting the @vineyard."*\n\n"I laughed at it, I did. Blamed it on @Stivius\' wine."*\n\n"I\'ll not laugh again."\n',
  '"Sapete, quella del babbo di @Marn che infesta la @vigna."*\n\n"Ci ridevo sopra, io. Davo la colpa al vino di @Stivius."*\n\n"Non ci riderò più."\n'),
 ('A086_Yorl', 114, 'ANSWER', 'stiv', 'R21', 'L002',
  'He removes a large hook from his pocket and begins to clean it as he talks.*\n\n"He\'s a strange little guy. He swore it was Gargoyles, and the whole town took his word."*\n\n"Never again." He flips the hook over and over examining it.\n',
  'Tira fuori di tasca un grosso gancio e comincia a pulirlo mentre parla.*\n\n"Quello è un ometto strano. Giurò che erano stati i gargoyle, e tutto il paese gli credette."*\n\n"Mai più." Rigira il gancio più e più volte, esaminandolo.\n'),
 ('A086_Yorl', 274, 'ANSWER', 'mich', 'R21', 'L002',
  '"Michael." He spits on the ground.*\n\n"Once one of Mondain\'s henchmen, always one. I should have thrown him off the pier years ago."\n',
  '"Michael." Sputa per terra.*\n\n"Chi è stato scagnozzo di Mondain lo resta per sempre. Avrei dovuto buttarlo giù dal molo anni fa."\n'),
 # Trenton dopo R22: Quenton «aggredito da un gargoyle» (src/converse/A082_Trenton.u6s:70-75, :106-111) e Michael
 # «un tipo riservato» (:160-163)
 ('A082_Trenton', 71, 'ANSWER', 'dela,marn', 'R22', 'L001',
  '"She has run the pier ever since her father, @Quenton, was killed."*\n\nHe coughs then clears his throat. "Not by a gargoyle, as it turns out."\n',
  '"Manda avanti il molo da quando suo padre, @Quenton, è stato ucciso."*\n\nTossisce, poi si schiarisce la voce. "Non da un gargoyle, a quanto pare."\n'),
 ('A082_Trenton', 107, 'ANSWER', 'garg', 'R22', 'L001',
  '"Huge fierce creatures, they are."*\n\n"And yet poor Quenton died without a @scream, and without a gargoyle anywhere near him. I should have seen it sooner."\n',
  '"Creature enormi e feroci, ecco cosa sono."*\n\n"Eppure il povero Quenton è morto senza @gridare, e senza un gargoyle nei paraggi. Avrei dovuto capirlo prima."\n'),
 ('A082_Trenton', 161, 'ANSWER', 'mich', 'R22', 'L001',
  'He sniffs the air as if smelling something bad.*\n\n"A very private sort, and now we know why. I\'ll thank you not to speak that name to me."\n',
  'Annusa l\'aria come se sentisse un cattivo odore.*\n\n"Un tipo molto riservato, e ora sappiamo perché. Vi sarei grato se quel nome non lo pronunciaste davanti a me."\n'),
 # Stivius dopo R23: il suo racconto dei gargoyle (src/converse/A084_Stivius.u6s:44-61, :120-137); restano «dark»,
 # «man», «knee», che dicono di forme alte quanto un uomo, inginocchiate: e' l'indizio di Origin, vero anche ora
 ('A084_Stivius', 45, 'ANSWER', 'tale', 'R23', 'L002',
  '"Everyone knows @Quenton\'s been haunting this town."*\n\n"If I\'d been @murdered like him, and everybody blamed the wrong ones... I\'d haunt it too. Yeah."\n',
  '"Lo sanno tutti che @Quenton ha infestato questo paese."*\n\n"Se mi avessero @assassinato come lui, e tutti avessero dato la colpa a quelli sbagliati... anch\'io lo infesterei. Sì."\n'),
 ('A084_Stivius', 51, 'ANSWER', 'ones,murd', 'R23', 'L002',
  '"It was late one night. I\'d come back from my fields... and from my cellar. Yeah."*\n\n"By @Gideon\'s garden I heard a @noise by the well, and saw some @dark forms hunched there."*\n\n"Wings and red eyes, that\'s what I told everybody. Truth is, I ran before I looked twice."\n',
  '"Era notte fonda. Tornavo dai miei campi... e dalla mia cantina. Sì."*\n\n"Vicino al giardino di @Gideon sentii un @rumore al pozzo, e vidi delle @sagome scure accucciate lì."*\n\n"Ali e occhi rossi, così ho raccontato a tutti. La verità è che scappai prima di guardare due volte."\n'),
 ('A084_Stivius', 121, 'ANSWER', 'huge,wing,evil,red,eyes', 'R23', 'L002',
  'He looks at his feet.*\n\n"Did I say that? I said a lot of things that night. Yeah."\n',
  'Si guarda i piedi.*\n\n"Ho detto così? Quella notte ne ho dette tante. Sì."\n'),
 ('A084_Stivius', 133, 'ANSWER', 'garg', 'R23', 'L002',
  '"Never saw one up close, truth be told."*\n\n"Them by the well... they were @kneeling, that\'s all I know."\n',
  '"A dire il vero, non ne ho mai visto uno da vicino."*\n\n"Quelli vicino al pozzo... stavano @inginocchiati, questo è tutto quello che so."\n'),
]


def blk(rid, end=None, wait=False):
    x = R[rid]
    s = '    IF %s d3:235 d3:%d FLAG d3:0 EQ LAND EVAL\n' % (x['cond'], x['bit'])
    if wait:
        s += '    WAIT\n'
    s += '    TEXT "%s"\n    SETF d3:235 EVAL d3:%d EVAL\n' % (esc(x['en']), x['bit'])
    if end:
        s += '    %s\n' % end
    return s + '    ENDIF\n'


def spegni(soglia, bit):
    """D14 a: il bit del karma si rispegne dieci punti sopra la soglia (50 per 40, 30 per 20)."""
    return '    IF 20 VAR d3:%d GE EVAL\n    CLEARF d3:235 EVAL d3:%d EVAL\n    ENDIF\n' % (soglia, bit)


def variante(v):
    """La variante di una risposta dopo la reazione (DOPO), con una riga di commento sopra."""
    sid, _, _, parole, rid, ciclo, en, _ = v
    x = R[rid]
    return ((';   F6.3: dopo %s (bit %d) la risposta a "%s" non smentisce la reazione (D18 a, allargata)\n'
             % (rid, x['bit'], parole))
            + '    IF d3:235 d3:%d FLAG EVAL\n    TEXT "%s"\n    JUMP %s\n    ENDIF\n' % (x['bit'], esc(en), ciclo))


def righe_dopo(sid):
    return ', '.join('"%s"' % v[3] for v in DOPO if v[0] == sid)


# Commenti in testa (dopo la prima riga del listato, o dopo l'intestazione gia' presente nel mod)
C = ('; F6.3, il mondo si accorge di te: lotti R2 e R3 (mappa/studio/PROGETTO_F6.md par. 3.3 e roadmap F6.3;\n'
     ';   D12-D19 tutte (a)). Ogni reazione una volta sola, col suo bit "gia\' detto", al piu\' una per conversazione;\n'
     ';   niente karma, oggetti o parole chiave nuove. Bit liberi riverificati il 9/10/2026 (f6/prove/f63/dialoghi/\n'
     ';   bit_f63.py, bit_prima.txt).\n')
DOPO_C = (';   Col bit acceso hanno una variante che non smentisce la reazione (D18 a, allargata come nella F6.2), con\n'
          ';   una riga di commento sopra ciascuna, le risposte a %s.\n')
COMM = {
 'A089_Marney': C +
 ';   R18 (lotto R2) subito dopo R17, prima di "What can I do for you?": il fantasma di Quenton ha trovato pace (bit 5\n'
 ';   di Quenton, mod/converse/A091_Quenton.u6s:125, che vuole il bit 5 di Michael: confronto avvenuto), bit 2 di\n'
 ';   Marney. L\'Avatar le porta le ultime parole del padre, "Watch over my Marney" (A091_Quenton.u6s:124), che ogni\n'
 ';   giocatore sente. R17 ora salta a L900, oltre R18: una cosa per volta, la runa prima.\n'
 + DOPO_C % righe_dopo('A089_Marney'),
 'A085_Marta': C +
 ';   R19 (lotto R2) dopo L001, prima di "What is it you need?": il fantasma di Quenton ha trovato pace (bit 5 di\n'
 ';   Quenton, mod/converse/A091_Quenton.u6s:125), bit 1 di Marta.\n'
 + DOPO_C % righe_dopo('A085_Marta'),
 'A083_Gideon': C +
 ';   R20 (lotto R2) dopo il saluto: il fantasma di Quenton ha trovato pace (bit 5 di Quenton,\n'
 ';   mod/converse/A091_Quenton.u6s:125), bit 1 di Gideon. Il salto del primo incontro va a L900, il blocco, come il\n'
 ';   ritorno.\n'
 + DOPO_C % righe_dopo('A083_Gideon'),
 'A086_Yorl': C +
 ';   R21 (lotto R2) dopo L001, prima di "What do ya need?": l\'Avatar ha affrontato Michael (bit 5 di Michael,\n'
 ';   mod/converse/A090_Michael.u6s:133; vale con Michael vivo o morto), bit 1 di Yorl.\n'
 + DOPO_C % righe_dopo('A086_Yorl'),
 'A082_Trenton': C +
 ';   R22 (lotto R2) dopo il saluto: l\'Avatar ha affrontato Michael (bit 5 di Michael,\n'
 ';   mod/converse/A090_Michael.u6s:133), bit 1 di Trenton. Il salto del primo incontro va a L900, il blocco, come il\n'
 ';   ritorno.\n'
 + DOPO_C % righe_dopo('A082_Trenton'),
 'A084_Stivius': C +
 ';   R23 (lotto R2, facoltativa: D12 a) dopo "What can I do you for?": l\'Avatar ha affrontato Michael (bit 5 di\n'
 ';   Michael, mod/converse/A090_Michael.u6s:133), bit 1 di Stivius. Il salto del ritorno va a L900, il blocco, come\n'
 ';   il primo incontro; dopo una compera di vino (JUMP L001) il blocco si ripassa, col bit gia\' acceso.\n'
 + DOPO_C % righe_dopo('A084_Stivius'),
 'A002_Dupre': C +
 ';   Lotto R3: Dupre parla solo se interrogato, dopo il suo saluto; le battute reggono anche se era presente\n'
 ';   (regola 17). Due reazioni, la prima salta oltre la seconda:\n'
 ';   bit 1 R24, Beh Lem (164) nella compagnia;\n'
 ';   bit 2 R27, karma sotto 40; il bit si rispegne col karma a 50 o piu\' (D14 a), cosi\' una nuova caduta si nota e\n'
 ';     un\'oscillazione attorno a 40 no. Non nomina una causa (regola 5).\n',
 'A003_Shamino': C +
 ';   Lotto R3: Shamino parla solo se interrogato, dopo il suo saluto; le battute reggono anche se era presente\n'
 ';   (regola 17). Due reazioni, la prima salta oltre la seconda:\n'
 ';   bit 1 R26, l\'Avatar ha parlato con un fuoco fatuo: bit 0 del byte 201, acceso dal fuoco fatuo a ogni colloquio\n'
 ';     (src/converse/B102_Wisp.u6s:12). Lo slot 201 e\' fisso anche nell'originale: i fuochi fatui veri prendono gli slot\n'
 ';     temporanei dal 224, e il bit resta dopo che se ne vanno, dopo un salvataggio e un caricamento\n'
 ';     (f6/prove/f63/dialoghi/prova_r26.txt). La battuta e\' quella corretta dalla revisione (Shamino ama la\n'
 ';     Foresta Profonda, :24, :28);\n'
 ';   bit 2 R29, karma sotto 40; il bit si rispegne col karma a 50 o piu\' (D14 a). Non nomina una causa.\n',
 'A004_Iolo': C +
 ';   Lotto R3: Iolo parla solo se interrogato, dopo il suo saluto (che finisce con una domanda: la reazione viene\n'
 ';   dopo, come per gli altri saluti non nominati dalla D17); le battute reggono anche se era presente (regola 17).\n'
 ';   Due reazioni, la prima salta oltre la seconda:\n'
 ';   bit 1 R25, la lingua gargoyle (variabile 21; nell'originale OBJLIST 0x1c4f);\n'
 ';   bit 2 R28, karma sotto 40; il bit si rispegne col karma a 50 o piu\' (D14 a). Non nomina una causa.\n',
 'A010_Chuckles': C +
 ';   Lotto R3, dopo il saluto. Due reazioni, la prima salta oltre la seconda:\n'
 ';   bit 2 R33, l\'Avatar ha conosciuto Smith, il cavallo dell\'indizio (bit 0 di Smith, 132,\n'
 ';     src/converse/B033_Smith.u6s:12): Chuckles non ripete l\'indizio;\n'
 ';   bit 1 R30, karma sotto 20 (il 20 e\' una nostra scelta, PROGETTO_F6.md par. 3.3); il bit si rispegne col karma a\n'
 ';     30 o piu\' (D14 a). Non nomina una causa.\n',
}

# modifiche: (riga della base, contenuto atteso, 'dopo'|'sostituisci', testo)
SPEC = {
 'A089_Marney': [(26, 'SETF d3:235 EVAL d3:1 EVAL', 'dopo', '    JUMP L900\n'),
                 (27, 'ENDIF', 'dopo', blk('R18') + 'L900:\n')],
 'A085_Marta': [(18, 'L001:', 'dopo', blk('R19'))],
 'A083_Gideon': [(22, 'TEXT "\\n\\n\\"Of course it is! Welcome back, traveler.\\"\\n"', 'dopo', 'L900:\n' + blk('R20', wait=True)),
                 (18, 'JUMP L001', 'sostituisci', '    JUMP L900\n')],
 'A086_Yorl': [(23, 'L001:', 'dopo', blk('R21'))],
 'A082_Trenton': [(13, 'TEXT "Recognizing you, his smile flickers a moment. \\"You have come back. Well?\\"\\n"', 'dopo',
                   'L900:\n' + blk('R22', wait=True)),
                  (11, 'JUMP L001', 'sostituisci', '    JUMP L900\n')],
 'A084_Stivius': [(22, 'TEXT "\\n\\"What can I do you for?\\"\\n"', 'dopo', 'L900:\n' + blk('R23', wait=True)),
                  (20, 'JUMP L002', 'sostituisci', '    JUMP L900\n')],
 'A002_Dupre': [(6, 'TEXT "\\"Yes, $P?\\""', 'dopo', spegni(50, 2) + blk('R24', 'JUMP L000', wait=True) + blk('R27', wait=True))],
 'A003_Shamino': [(5, 'TEXT "\\"Yes, my friend?\\""', 'dopo', spegni(50, 2) + blk('R26', 'JUMP L000', wait=True) + blk('R29', wait=True))],
 'A004_Iolo': [(6, 'TEXT "\\"Well, $P, do you need @help with something? Or maybe you\'ve got time for a @story, eh?\\""', 'dopo',
                spegni(50, 2) + blk('R25', 'JUMP L000', wait=True) + blk('R28', wait=True))],
 'A010_Chuckles': [(5, 'TEXT "\\"Ho eyo he hum, I\'ve got a @clue! It\'s important, and just for you!\\""', 'dopo',
                    spegni(30, 1) + blk('R33', 'JUMP L000', wait=True) + blk('R30', wait=True))],
}
for _v in DOPO:                 # le varianti, nella riga della base dopo la quale vanno
    SPEC[_v[0]].append((_v[1], _v[2], 'dopo', variante(_v)))


def base_path(sid):
    p = os.path.join(PRIMA, sid + '.u6s')
    return p if os.path.exists(p) else os.path.join(SRC, sid + '.u6s')


def applica(sid):
    righe = open(base_path(sid), encoding='latin-1').read().split('\n')
    for n, atteso, modo, testo in sorted(SPEC[sid], key=lambda e: -e[0]):
        assert righe[n - 1].strip() == atteso, (sid, n, righe[n - 1])
        nuove = testo.rstrip('\n').split('\n')
        if modo == 'dopo':
            righe[n:n] = nuove
        else:
            righe[n - 1:n] = nuove
    # il commento: dopo l'intestazione (le righe ';' iniziali)
    k = 0
    while k < len(righe) and righe[k].startswith(';'):
        k += 1
    righe[k:k] = COMM[sid].rstrip('\n').split('\n')
    return '\n'.join(righe)


def traduzioni():
    """(contesto, msgid) -> msgstr delle voci nuove della F6.3."""
    T = {}
    for x in R.values():
        T[(x['listato'], x['en'])] = x['it']
    for v in DOPO:
        T[(v[0], v[6])] = v[7]
    return T


def elenco():
    out = []
    for rid in sorted(R):
        x = R[rid]
        if x['impresa'] == 'karma':
            ripetuta = 'una volta; il bit si rispegne col karma a %d o piu\'' % SOGLIA_SPEGNI[rid]
        else:
            ripetuta = 'una volta sola'
        out.append({
            'id': rid, 'png': x['png'], 'npc': x['npc'], 'listato': 'mod/converse/%s.u6s' % x['listato'],
            'lotto': x['lotto'], 'facoltativa': rid in FACOLTATIVE, 'impresa': x['impresa'],
            'condizione': x['condizione'],
            'condizione_listato': '%s d3:235 d3:%d FLAG d3:0 EQ LAND' % (x['cond'], x['bit']),
            'bit_gia_detto': {'npc': x['npc'], 'bit': x['bit']},
            'ripetuta': ripetuta,
            'stato_di': 'giocatore',
            'en': x['en'], 'it': x['it'], 'fonte': x['fonte'],
        })
    return out


def main():
    scrivi = '--scrivi' in sys.argv
    if '--elenco' not in sys.argv:
        dest = MOD if scrivi else os.path.join(SCRATCH, 'listati_f63')
        os.makedirs(dest, exist_ok=True)
        for sid in SPEC:
            t = applica(sid)
            p = os.path.join(dest, sid + '.u6s')
            if scrivi and os.path.exists(p):
                oggi = open(p, encoding='latin-1').read()
                if oggi != t and oggi != open(base_path(sid), encoding='latin-1').read() and '; F6.3,' not in oggi:
                    sys.exit('%s: il listato di mod/ non e\' ne\' la base ne\' il risultato: qualcuno l\'ha cambiato' % p)
            open(p, 'w', encoding='latin-1').write(t)
            print('scritto', p)
    f62 = json.load(open(ELENCO_F62, encoding='utf-8'))
    r1 = [dict(v, lotto=v.get('lotto', 'R1')) for v in f62['reazioni']]
    # R17 di Marney (lotto R1): dalla F6.3 il blocco salta a L900, oltre R18 (la condizione non cambia)
    for v in r1:
        if v['id'] == 'R17':
            v['nota_f63'] = 'dalla F6.3 il blocco chiude con JUMP L900, oltre R18 (lotto R2): una cosa per volta'
    tutte = sorted(r1 + elenco(), key=lambda v: v['id'])
    doc = {
        'descrizione': 'Tutte le reazioni del «mondo si accorge di te» nei listati di mod/converse e in '
                       'traduzione/dialoghi.po: il lotto R1 (F6.2, le imprese: 19 reazioni, da '
                       'f6/prove/f62/dialoghi/elenco.json), il lotto R2 (F6.3, Skara Brae dopo Quenton: R18-R23, con '
                       'la facoltativa R23) e il lotto R3 (F6.3, i compagni e Chuckles: R24-R30, R33). Generato da '
                       'f6/prove/f63/dialoghi/reazioni_f63.py.',
        'regole': f62['regole'] + ' Nel lotto R3 i compagni parlano solo se interrogati, dopo il loro saluto, con '
                  'battute che reggono anche se erano presenti (regola 17); il bit del karma si rispegne a 50 '
                  '(Dupre, Iolo, Shamino) e a 30 (Chuckles). Dopo R18-R23 le risposte di Skara Brae che le '
                  'smentirebbero hanno una variante dietro lo stesso bit (dopo_la_reazione).',
        'reazioni': tutte,
        'dopo_la_reazione': f62['dopo_la_reazione'] + [
            {'listato': 'mod/converse/%s.u6s' % sid, 'reazione': rid, 'parole': parole,
             'condizione': 'bit %d di %s (%d)' % (R[rid]['bit'], R[rid]['png'], R[rid]['npc']),
             'en': en, 'it': it,
             'nota': 'non e\' una reazione: la risposta di sempre, detta come chi ha gia\' detto %s' % rid}
            for sid, _, _, parole, rid, _, en, it in DOPO],
    }
    json.dump(doc, open(os.path.join(QUI, 'elenco.json'), 'w'), ensure_ascii=False, indent=1)
    print('scritto', os.path.join(QUI, 'elenco.json'), '(%d reazioni, %d varianti)' % (len(tutte), len(doc['dopo_la_reazione'])))


if __name__ == '__main__':
    main()
