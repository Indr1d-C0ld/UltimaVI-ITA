#!/usr/bin/env python3
"""F6.2, lotto R1 del «mondo si accorge di te» (PROGETTO_F6.md par. 3.3; D12-D19, tutte (a)): le 19 reazioni
delle imprese (17 piu' le facoltative R14 e R32) innestate sui listati di OGGI.

Nato da f6/prove/reazioni/reazioni.py (le bozze dell'8/10, scritte prima della F5.7 e della F6.1), con:
  - la base giusta: il listato di mod/converse com'era prima della F6.2 (copia in f6/prima_f62/mod/converse)
    dove c'e' (Anya della F6.1, Cullen della F5.7), altrimenti quello di src/converse;
  - le undici battute corrette dalla revisione (PROGETTO_F6.md par. 3.3, tabella, e par. 8.1; le inglesi da
    f6/critica_fedelta.md) e il bit del karma che si rispegne dieci punti sopra la soglia (D14 a);
  - il commento in testa a ogni listato;
  - per Aganar (D18 a) tre risposte coerenti dopo R31 ("rune", "penu", "beyv"), che altrimenti lo farebbero
    parlare di Beyvin come di un vivo subito dopo averlo pianto;
  - dal collaudo DOS (correzione del 9/10): lo stesso per Nomaan ("rune", "hole" dopo R12), Lenora ("rune" dopo R13),
    Boskin ("rune" dopo R14) e Marney ("rune" dopo R17), che dicevano la runa ancora perduta subito dopo averla
    riconosciuta (DOPO, qui sotto). In quei quattro listati la spiegazione sta in una riga di commento sopra la
    variante, non in testa: cosi' le righe dei blocchi citate dal sito non si spostano.

    python3 reazioni_f62.py                 scrive i listati in SCRATCH/listati_f62 e l'elenco, non tocca mod/
    python3 reazioni_f62.py --scrivi        scrive i listati in mod/converse (solo se la base non e' cambiata)
    python3 reazioni_f62.py --elenco        scrive solo elenco.json qui accanto

Le traduzioni al «voi» (T) le usa po_f62.py.
"""
import json
import os
import sys

ROOT = '/data/claude/ultima6'
SRC = os.path.join(ROOT, 'src', 'converse')
MOD = os.path.join(ROOT, 'mod', 'converse')
PRIMA = os.path.join(ROOT, 'mappa/studio/_lavoro/f6/prima_f62/mod/converse')
QUI = os.path.dirname(os.path.abspath(__file__))
SCRATCH = os.environ.get('SCRATCH', '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f62/dialoghi')


def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')


OBJ = lambda o: 'd3:%d d3:0 OBJINPARTY d4:32769 NE' % o      # noqa: E731
# R01: le otto rune ritrovate (D16 a), possedute o in custodia. Onesta', Valore, Giustizia, Spiritualita', Umilta':
# la runa nella compagnia (anche in una borsa: OBJINPARTY la trova nei due motori, f6/reazioni.md:44-45).
# Compassione: la 243 nella compagnia oppure il bit 6 di Ariana, «runa data» (mod/converse/A013_Ariana.u6s:164, mai
# spento), che comprende il bit 2, «runa riportata» (:256, raggiungibile solo col bit 6, :120). Sacrificio: la 246
# oppure il bit 6 di Selganor, «entrato nella gilda, runa data» (src/converse/A064_Selganor.u6s:165-166). Onore: la
# 247 oppure il bit 4 di Whitsaber, «runa riportata almeno una volta» (mod/converse/A076_Whitsaber.u6s:196).
# In due IF: l'espressione intera sarebbe di 65 elementi, e Origin non supera mai i 47 (Homer, B017:8; la bozza
# con 53 e' provata nell'originale, f6/reazioni.md:44-45). R01A: le cinque rune senza custodia (29 elementi), negato e
# unito al bit «gia' detto»: se manca una runa o la battuta e' gia' detta si salta a L901. R01B: le tre con la
# custodia (29 elementi).
R01A = ' '.join([OBJ(242), OBJ(244), 'LAND', OBJ(245), 'LAND', OBJ(248), 'LAND', OBJ(249), 'LAND'])
R01B = (OBJ(243) + ' d3:13 d3:6 FLAG LOR ' + OBJ(246) + ' d3:64 d3:6 FLAG LOR LAND '
        + OBJ(247) + ' d3:76 d3:4 FLAG LOR LAND')
R01C = R01A + ' ' + R01B + ' LAND'      # la condizione logica intera, per l'elenco

R = {}


def r(rid, sid, npc, png, bit, cond, cond_it, en, it, fonte, impresa, sempre=False):
    R[rid] = dict(id=rid, listato=sid, npc=npc, png=png, bit=bit, cond=cond, condizione=cond_it, en=en, it=it,
                  fonte=fonte, impresa=impresa, sempre=sempre)


# ------------------------------------------------------------------------------------------- Lord British (D15 a, D17 a)
r('R01', 'A005_Lord_British', 5, 'Lord British', 1, R01C,
  'le otto rune, possedute o in custodia: 242, 244, 245, 248, 249 nella compagnia; Compassione = 243 nella compagnia '
  'oppure bit 6 di Ariana (13, runa data; comprende il bit 2, runa riportata); Sacrificio = 246 oppure bit 6 di '
  'Selganor (64); Onore = 247 oppure bit 4 di Whitsaber (76, runa riportata)',
  '"All eight runes of virtue, found again! Not since the Codex was recovered have they answered to a single hand. Britannia hath not forgotten."*\n\n',
  '"Tutte e otto le rune delle virtù, ritrovate! Da quando fu recuperato il Codex non avevano più risposto a una sola mano. Britannia non ha dimenticato."*\n\n',
  'f6/reazioni.md:392-404; f6/critica_fedelta.md:46-47; PROGETTO_F6.md par. 3.3 (R01), D16 a', 'missione_avatar/otto_rune')
r('R02', 'A005_Lord_British', 5, 'Lord British', 2, '21 VAR', 'l\'Avatar sa il gargoyle (variabile 21; nell'originale OBJLIST 0x1c4f)',
  '"I am told thou canst now speak the tongue of the gargoyles. Learn what thou canst of them: we know so little of our foe."*\n\n',
  '"Mi dicono che ora sapete parlare la lingua dei gargoyle. Imparate da loro quanto potete: sappiamo così poco del nostro nemico."*\n\n',
  'f6/reazioni.md:492-493', 'terra_gargoyle/lingua')
r('R03', 'A005_Lord_British', 5, 'Lord British', 3, '20 VAR d3:40 LT', 'karma sotto 40; il bit si rispegne col karma a 50 o piu\'',
  '"Troubling tales of thy deeds have reached this court. The people look to the Avatar: give them no cause to doubt."*\n\n',
  '"A questa corte giungono voci inquietanti sulle vostre azioni. Il popolo guarda all\'Avatar: non dategli motivo di dubitare."*\n\n',
  'f6/reazioni.md:494-495; D14 a (PROGETTO_F6.md par. 3.3, «Il karma basso»)', 'karma')
# ------------------------------------------------------------------------------------------- Geoffrey (al posto della sua frase, BYE)
r('R04', 'A007_Geoffrey', 7, 'Geoffrey', 1, 'd3:193 0 FLAG', 'bit 0 dell\'altare della Compassione (193): ha meditato col mantra giusto',
  '"$P! Word hath come that thou hast meditated at the altar of Compassion, under the very noses of the gargoyles. Ten of my best men could not do as much."*\n\n"The survivors at Cove will be glad to hear of it."\n',
  '"$P! Mi giunge notizia che avete meditato presso l\'altare della Compassione, sotto il naso dei gargoyle. Dieci dei miei uomini migliori non ci sono riusciti."*\n\n"I superstiti di Cove saranno lieti di saperlo."\n',
  'f6/critica_fedelta.md:62-63; src/converse/B094_Compassion.u6s:21, 82-85', 'santuari/compassione')
r('R05', 'A007_Geoffrey', 7, 'Geoffrey', 2, 'd3:164 INPARTY', 'Beh Lem (164) nella compagnia',
  'At the sight of Beh Lem his hand flies to his sword.*\n\n"A gargoyle?! At thy side?" Slowly he lowers his hand. "If he walks with thee, $P, I shall trust thy judgment. But my guards will watch him."\n',
  'Alla vista di Beh Lem porta di scatto la mano alla spada.*\n\n"Un gargoyle?! Al vostro fianco?" Abbassa piano la mano. "Se cammina con voi, $P, mi fiderò del vostro giudizio. Ma le mie guardie lo terranno d\'occhio."\n',
  'f6/reazioni.md:501-503', 'terra_gargoyle/beh_lem')
r('R06', 'A007_Geoffrey', 7, 'Geoffrey', 3, '20 VAR d3:20 LT', 'karma sotto 20; il bit si rispegne col karma a 30 o piu\'',
  '"$P, I have served this crown too long to look away. Whatever thou hast been about, mend it."\n',
  '"$P, servo questa corona da troppo tempo per voltarmi dall\'altra parte. Qualunque cosa abbiate fatto, rimediate."\n',
  'f6/critica_fedelta.md:197; D14 a', 'karma')
# ------------------------------------------------------------------------------------------- Nystul (sempre, D13 a)
r('R07', 'A006_Nystul', 6, 'Nystul', 1, 'd3:33 d3:7 FLAG', 'bit 7 di Mariah (33): ha esaminato il libro; detta a ogni visita',
  '"Mariah hath sent word that thou didst bring her the book. If any can unravel that strange tongue, \'tis she."\n*\n"There is naught else I can help thee with at this time."\n',
  '"Mariah mi ha fatto sapere che le avete portato il libro. Se qualcuno può sciogliere quella lingua misteriosa, è lei."\n*\n"Per ora non c\'è altro in cui possa aiutarvi."\n',
  'f6/reazioni.md:507-509; src/converse/A033_Mariah.u6s:84-86; traduzione/dialoghi.po:1561-1562', 'libro_profezie/prima_lettura',
  sempre=True)
# ------------------------------------------------------------------------------------------- Mariah (prima del saluto)
r('R08', 'A033_Mariah', 33, 'Mariah', 1, '21 VAR', 'l\'Avatar sa il gargoyle; solo dopo la prova di magia (bit 5)',
  'She looks up from her books, her eyes shining.*\n\n"Is it true? Thou canst speak the gargoyles\' tongue? I would give a year in the library for a single lesson!"*\n\n',
  'Alza gli occhi dai libri, raggiante.*\n\n"Dunque è vero? Sapete parlare la lingua dei gargoyle? Darei un anno di biblioteca per una sola lezione!"*\n\n',
  'f6/reazioni.md:513-515; src/converse/A033_Mariah.u6s:35', 'terra_gargoyle/lingua')
# ------------------------------------------------------------------------------------------- Anya (prima del saluto, dopo Matt)
r('R10', 'A015_Anya', 15, 'Anya', 6, 'd3:13 d3:6 FLAG d3:13 d3:5 FLAG LAND',
  'bit 6 di Ariana (runa data) e bit 5 di Ariana (permesso mai dato): la runa avuta mentendo',
  'Her smile fades when she sees you.*\n\n"Ariana says thou didst tell her I had given thee leave to borrow her rune. I gave no such leave, $G."*\n\n"I had thought honesty mattered more to thee."',
  'Il suo sorriso si spegne quando vi vede.*\n\n"Ariana dice che le avete raccontato che vi avevo dato il permesso di prendere la runa. Io non ve l\'ho mai dato, $G."*\n\n"Credevo che l\'onestà vi stesse più a cuore."',
  'f6/reazioni.md:521-529; mod/converse/A013_Ariana.u6s:155-165; mod/converse/A015_Anya.u6s:175-180', 'runa_compassione')
r('R09', 'A015_Anya', 15, 'Anya', 6, 'd3:13 d3:6 FLAG d3:13 d3:5 FLAG d3:0 EQ LAND',
  'bit 6 di Ariana (runa data) senza il bit 5 (permesso dato da Anya)',
  '"Ariana tells me she lent thee her rune. She hath talked of naught else since: her rune, in the hands of the Avatar!"*\n\n',
  '"Ariana mi ha detto di avervi prestato la sua runa. Da allora non parla d\'altro: la sua runa, nelle mani dell\'Avatar!"*\n\n',
  'f6/reazioni.md:519-520', 'runa_compassione')
# ------------------------------------------------------------------------------------------- le citta' delle rune (dopo il saluto)
r('R11', 'A025_Cullen', 25, 'Cullen', 1, 'd3:9 INPARTY', 'Sherry (9) nella compagnia',
  '\n\nHe spots Sherry and freezes.*\n\n"A mouse? In my bakery?!" He peers closer. "Wait... is that not Lord British\'s little friend?"*\n\n"Well, just this once. But she keeps her whiskers out of my dough!"',
  '\n\nVede Sherry e resta di sasso.*\n\n"Un topo? Nel mio forno?!" Guarda meglio. "Un momento... non è la piccola amica di Lord British?"*\n\n"E va bene, per stavolta. Ma che tenga i baffi lontani dal mio impasto!"',
  'f6/reazioni.md:534-535', 'sherry/si_unisce')
r('R12', 'A044_Nomaan', 44, 'Nomaan', 1, OBJ(244), 'la Runa del Valore (244) nella compagnia',
  '\n\nYou show him the Rune of Valour. His eyes widen. "The Rune of Valour! The very one the rat ran off with!"*\n\n"How didst thou... nay, I\'ll not ask. Keep it, $G: \'tis in worthier hands than mine."',
  '\n\nGli mostrate la Runa del Valore. Spalanca gli occhi. "La Runa del Valore! Proprio quella che si portò via il ratto!"*\n\n"Come avete fatto... no, non ve lo chiedo. Tenetela, $G: è in mani più degne delle mie."',
  'f6/critica_fedelta.md:108, 179; src/converse/A044_Nomaan.u6s:3, 85, 99-111', 'runa_valore')
r('R13', 'A059_Lenora', 59, 'Lenora', 2, OBJ(245), 'la Runa della Giustizia (245) nella compagnia; non se Lenora e\' offesa (bit 1)',
  '\n\n"So the Rune of Justice is found at last. Bear it justly, Avatar; and when thy quest is done, remember it was sent here for safekeeping."',
  '\n\n"Dunque la Runa della Giustizia è stata ritrovata, finalmente. Portatela con giustizia, Avatar; e a impresa compiuta, ricordate che fu mandata qui perché la custodissimo."',
  'f6/critica_fedelta.md:116, 179; src/converse/A059_Lenora.u6s:38, 42', 'runa_giustizia')
r('R14', 'A060_Boskin', 60, 'Boskin', 2, OBJ(245), 'la Runa della Giustizia (245) nella compagnia; non se Boskin non ha ancora parlato (bit 1)',
  '\n\nHe grins through the bars. "So you found it under the plant! Now, about gettin\' me out of \'ere..."',
  '\n\nSogghigna dietro le sbarre. "Allora l\'avete trovata, sotto la pianta! E mo\', pe\' tirarmi fuori de qua..."',
  'f6/critica_fedelta.md:124; src/converse/A060_Boskin.u6s:18, 36; l\'italiano nel romanesco leggero che la traduzione '
  'gli da\' ovunque, come "Dovete tirarmi @fuori de qua" (traduzione/dialoghi.po, A060_Boskin)', 'runa_giustizia')
r('R15', 'A066_Gwenno', 66, 'Gwenno', 1, 'd3:64 d3:6 FLAG', 'bit 6 di Selganor (64): nella gilda degli artigiani',
  '\n\n"A full member of the guild now! So you learned \'Stones\' after all. Iolo will be unbearable about it."',
  '\n\n"Ora fate parte della gilda a pieno titolo! Allora l\'avete imparata, \'Pietre\'. Iolo non la smetterà più di vantarsene."',
  'f6/critica_fedelta.md:92; src/converse/A066_Gwenno.u6s:6-10, 115; src/converse/A064_Selganor.u6s:158-166', 'runa_sacrificio/gilda')
r('R16', 'A094_Conor', 94, 'Conor', 1, OBJ(249), 'la Runa dell\'Umilta\' (249) nella compagnia',
  '\n\nHe looks a little embarrassed.*\n\n"Lord Antonio tells me you gave him my name, as the humblest man in town. I am sure there are many here humbler than I."',
  '\n\nSembra un po\' imbarazzato.*\n\n"Lord Antonio mi ha detto che gli avete fatto il mio nome, come dell\'uomo più umile del paese. Sono certo che qui ce ne sono tanti più umili di me."',
  'f6/reazioni.md:549-552; src/converse/A092_Antonio.u6s:62, 103-107', 'runa_umilta')
r('R17', 'A089_Marney', 89, 'Marney', 1, OBJ(248), 'la Runa della Spiritualita\' (248) nella compagnia',
  '\nYou show her the rune, and her hand flies to her mouth.*\n\n"In my own hope chest, all this time! Father hid it where only love would look."\n',
  '\nLe mostrate la runa, e lei si porta una mano alla bocca.*\n\n"Nella mia cassa del corredo, per tutto questo tempo! Mio padre l\'aveva nascosta dove l\'avrebbe cercata solo l\'amore."\n',
  'f6/critica_fedelta.md:179; src/converse/A089_Marney.u6s:69, 83-87; traduzione/dialoghi.po:25788', 'runa_spiritualita')
r('R31', 'A039_Aganar', 39, 'Aganar', 1, OBJ(242), 'la Runa dell\'Onesta\' (242) nella compagnia: Aganar capisce che Beyvin e\' morto (D18 a)',
  '\n\nYou show him the Rune of Honesty. For a long moment he says nothing.*\n\n"I gave that stone into Beyvin\'s keeping. He would never have parted with it while he lived."*\n\n"So he is gone, and I never knew. Rest well, old friend. Keep it safe, Avatar: \'tis what he would have wanted."',
  '\n\nGli mostrate la Runa dell\'Onestà. Per un lungo momento non dice nulla.*\n\n"Quella pietra l\'avevo affidata a Beyvin. Finché era vivo, non se ne sarebbe mai separato."*\n\n"Dunque se n\'è andato, e io non ne sapevo niente. Riposa in pace, vecchio amico. Custoditela bene, Avatar: è quello che lui avrebbe voluto."',
  'f6/reazioni.md:559-566; f6/critica_fedelta.md:179; src/converse/A039_Aganar.u6s:58, 70; mod/converse/A041_Penumbra.u6s:46-56', 'runa_onesta')
r('R32', 'B025_Gertan', 124, 'Gertan', 1, 'd3:193 0 FLAG', 'bit 0 dell\'altare della Compassione (193): ha meditato col mantra giusto',
  '\n\nHe raises himself painfully on one elbow.*\n\n"Thou hast spoken the mantra at the very altar where my men fell? Then they did not fall for nothing."',
  '\n\nSi solleva a fatica su un gomito.*\n\n"Avete recitato il mantra proprio all\'altare dove caddero i miei uomini? Allora non sono caduti invano."',
  'f6/critica_fedelta.md:65-66; src/converse/B025_Gertan.u6s:36-38', 'santuari/compassione')

FACOLTATIVE = ('R14', 'R32')

# Dopo la reazione (D18 a, allargata): le risposte che subito dopo la reazione la smentirebbero nella stessa
# conversazione hanno una variante dietro il bit «gia' detto» della reazione, davanti al TEXT originale, col salto al
# ciclo dell'originale (IF bit / TEXT / JUMP / ENDIF). Niente parole chiave nuove, niente karma ne' oggetti; le @parole
# sono quelle che l'originale gia' evidenzia in quella risposta. Prima Aganar (R31): tre risposte che non lo fanno
# parlare di Beyvin come di un vivo. Poi, dal collaudo DOS della F6.2 (f6/prove/f62/col-dos, schermate c1__h02, c1__i10,
# c2__l01, c1d__u01): Nomaan, Lenora, Boskin e Marney, che a «runa» (Nomaan anche a «tana») dicevano la runa ancora
# perduta subito dopo averla riconosciuta.
#   (listato, riga della base, contenuto atteso, parole, reazione, ciclo, en, it)
DOPO = [
 ('A039_Aganar', 57, 'ANSWER', 'rune,care', 'R31', 'L000',
  '"I had entrusted it to Beyvin, the most honest man I ever knew. Now that he is gone, let it serve thy quest."',
  '"L\'avevo affidata a Beyvin, l\'uomo più onesto che abbia mai conosciuto. Ora che non c\'è più, che serva alla vostra impresa."'),
 ('A039_Aganar', 65, 'ANSWER', 'penu', 'R31', 'L000',
  '"I never could see what Beyvin saw in her."',
  '"Non ho mai capito che cosa ci trovasse Beyvin, in lei."'),
 ('A039_Aganar', 69, 'ANSWER', 'beyv', 'R31', 'L000',
  '"Beyvin is gone. Moonglow hath lost its most honest man."',
  '"Beyvin non c\'è più. Moonglow ha perso il suo uomo più onesto."'),
 # Nomaan: «rune» (src/converse/A044_Nomaan.u6s:77-82) e l'ultima riga di «hole» (:105-112), dopo i due WAIT
 ('A044_Nomaan', 78, 'ANSWER', 'rune', 'R12', 'L001',
  '"I won it in a tourney once - and now thou hast it. There\'s a fine @tale about it!"',
  '"Una volta la vinsi in un torneo... e ora ce l\'avete voi. C\'è una bella @storia in proposito!"'),
 ('A044_Nomaan', 110, 'WAIT', 'hole', 'R12', 'L001',
  '\n\n"To no avail, though. We never saw it again, until thou didst show it me."',
  '\n\n"Ma fu inutile. Non l\'abbiamo più rivista, finché non me l\'avete mostrata voi."'),
 # Lenora: «rune» (src/converse/A059_Lenora.u6s:44-49); @thief come nell'originale (parole thie,caug,wher)
 ('A059_Lenora', 45, 'ANSWER', 'rune', 'R13', 'L000',
  '"A @thief stole it from the grave of our former Lord Mayor. Now it is in thy keeping: see that it cometh back here when thy quest is done."',
  '"Un @ladro l\'ha rubata dalla tomba del nostro precedente Sindaco. Ora ce l\'avete voi: fate in modo che torni qui, a impresa compiuta."'),
 # Boskin: «rune» (src/converse/A060_Boskin.u6s:50-53), nel romanesco leggero della sua traduzione ("lasciamme @anda'")
 ('A060_Boskin', 51, 'ANSWER', 'rune', 'R14', 'L001',
  '"You\'ve got it already, ain\'t you? So what about lettin\' me @go?"',
  '"Ce l\'avete già, no? E allora, che ne dite de lasciamme @andà?"'),
 # Marney: «rune» (src/converse/A089_Marney.u6s:83-88); le sue risposte finiscono con \n, perche' L002 e' subito ASK
 ('A089_Marney', 84, 'ANSWER', 'rune', 'R17', 'L002',
  '"My father was the caretaker of the rune stone. He hid it in my hope chest, and I never knew."\n',
  '"Mio padre era il custode della runa. L\'aveva nascosta nella mia cassa del corredo, e io non l\'ho mai saputo."\n'),
]


def blk(rid, end=None, wait=False):
    x = R[rid]
    cond = x['cond'] if x['sempre'] else '%s d3:235 d3:%d FLAG d3:0 EQ LAND' % (x['cond'], x['bit'])
    s = '    IF %s EVAL\n' % cond
    if wait:
        s += '    WAIT\n'
    s += '    TEXT "%s"\n    SETF d3:235 EVAL d3:%d EVAL\n' % (esc(x['en']), x['bit'])
    if end:
        s += '    %s\n' % end
    return s + '    ENDIF\n'


def blk_r01():
    """R01 in due IF (vedi R01A e R01B): niente IF annidati, si esce con JUMP come Origin."""
    x = R['R01']
    return ('    IF %s d3:0 EQ d3:235 d3:1 FLAG LOR EVAL\n    JUMP L901\n    ENDIF\n' % R01A
            + '    IF %s EVAL\n    TEXT "%s"\n    SETF d3:235 EVAL d3:1 EVAL\n    JUMP L900\n    ENDIF\n' % (R01B, esc(x['en'])))


def spegni(soglia, bit):
    """D14 a: il bit del karma si rispegne dieci punti sopra la soglia (50 per 40, 30 per 20)."""
    return '    IF 20 VAR d3:%d GE EVAL\n    CLEARF d3:235 EVAL d3:%d EVAL\n    ENDIF\n' % (soglia, bit)


def variante(v):
    """La variante al passato di una risposta (DOPO): Aganar com'era (spiegata nel commento in testa); gli altri con una
    riga di commento sopra, che non sposta le righe dei blocchi citate da reazioni.json, catalogo.json e indizi.json."""
    sid, _, _, parole, rid, ciclo, en, _ = v
    x = R[rid]
    s = ''
    if sid != 'A039_Aganar':
        s = (';   F6.2: dopo %s (bit %d) la risposta a "%s" sa che la runa e\' ritrovata (D18 a, allargata, come Aganar)\n'
             % (rid, x['bit'], parole))
    return s + '    IF d3:235 d3:%d FLAG EVAL\n    TEXT "%s"\n    JUMP %s\n    ENDIF\n' % (x['bit'], esc(en), ciclo)


# Commenti in testa (dopo la prima riga del listato, o dopo l'intestazione gia' presente nel mod)
C = '; F6.2, il mondo si accorge di te: lotto R1, le imprese (mappa/studio/PROGETTO_F6.md par. 3.3; D12-D19 tutte (a)).\n'
COMM = {
 'A005_Lord_British': C +
 ';   Tre reazioni prima del saluto di ritorno (D15 a, D17 a: il saluto finisce con una domanda), dopo L008:,\n'
 ';   cioe\' solo quando l\'Avatar ha gia\' la chiave (la chiave smarrita, L007, salta tutto). Una per conversazione:\n'
 ';   R01 e R02 saltano a L900, il saluto. Ognuna una volta sola, col suo bit "gia\' detto":\n'
 ';   bit 1 R01, le otto rune ritrovate: 242, 244, 245, 248, 249 nella compagnia (anche in una borsa); la Compassione\n'
 ';     col bit 6 di Ariana (runa data, mai spento: comprende il bit 2, runa riportata, F6.1); il Sacrificio col bit 6\n'
 ';     di Selganor (gilda, runa data); l\'Onore con la 247 nella compagnia oppure il bit 4 di Whitsaber (riportata\n'
 ';     almeno una volta, F6.1). Contano dunque anche le rune in custodia (D16 a). Condizione provata nell'originale.\n'
 ';   bit 2 R02, la lingua gargoyle (variabile 21; nell'originale OBJLIST 0x1c4f).\n'
 ';   bit 3 R03, karma sotto 40; il bit si rispegne col karma a 50 o piu\' (D14 a), cosi\' una nuova caduta si nota\n'
 ';     e un\'oscillazione attorno a 40 no. Non nomina una causa (regola 5). Niente karma, oggetti o parole nuove.\n'
 ';   Bit liberi riverificati il 9/10/2026 (f6/prove/f62/dialoghi/bit_f62.py); restano liberi il 4 e il 6.\n',
 'A006_Nystul': C +
 ';   R07 al posto del sollecito di L001 ("Hast thou gone to the Lycaeum..."), superato quando Mariah ha esaminato il\n'
 ';   libro (bit 7 di Mariah, src/converse/A033_Mariah.u6s:85): da allora la dice a ogni visita (D13 a, l\'eccezione),\n'
 ';   con la frase finale dell\'originale, e chiude con BYE. Il bit 1 di Nystul si accende per il sito.\n',
 'A007_Geoffrey': C +
 ';   Tre reazioni al posto della sua frase di sempre (L001, dopo il primo incontro), ognuna con BYE come lui:\n'
 ';   bit 1 R04, ha meditato all\'altare della Compassione (bit 0 di 193, acceso dal mantra giusto,\n'
 ';     src/converse/B094_Compassion.u6s:82-85; si azzera all\'ottavo santuario: chi arriva dopo puo\' non sentirla);\n'
 ';   bit 2 R05, Beh Lem (164) nella compagnia;\n'
 ';   bit 3 R06, karma sotto 20; il bit si rispegne col karma a 30 o piu\' (D14 a). Non nomina una causa.\n'
 ';   Bit liberi riverificati il 9/10/2026; restano liberi il 4, il 5 e il 6.\n',
 'A015_Anya': C +
 ';   R09/R10 prima del saluto (D17 a), subito dopo i blocchi di Matt, che saltano gia\' via: una cosa per volta.\n'
 ';   Bit 6 di Anya, uno solo per le due (l\'una o l\'altra): R10 se Ariana ha dato la runa (bit 6 di Ariana) col\n'
 ';   permesso mai dato (bit 5 di Ariana: l\'Avatar ha mentito), e salta a L002, niente benvenuto dopo il\n'
 ';   rimprovero; R09 se la runa e\' stata data col permesso. Non toccano il karma (la bugia costa gia\' -10,\n'
 ';   A013 L004) e restano vere anche con la runa riportata ad Ariana. Resta libero il 7.\n',
 'A025_Cullen': C +
 ';   R11 dopo la stretta di mano: Sherry (9) nella compagnia, bit 1 di Cullen, una volta sola. Il bit 2 resta per\n'
 ';   la carita\' del fornaio, se mai la si scegliesse (D28 b, non scelta).\n',
 'A033_Mariah': C +
 ';   R08 prima del saluto (D17 a), solo dopo la prova di magia (bit 5): la lingua gargoyle (variabile 21; nell'originale\n'
 ';   OBJLIST 0x1c4f), bit 1 di Mariah, una volta sola.\n',
 'A039_Aganar': C +
 ';   R31 dopo il saluto: la Runa dell\'Onesta\' (242) nella compagnia, bit 1 di Aganar, una volta sola. Aganar capisce\n'
 ';   che Beyvin e\' morto (D18 a): chiude l\'incoerenza dell\'originale, in cui lo crede vivo (L000 "beyv", "rune")\n'
 ';   mentre Penumbra lo sa sepolto con la runa (mod/converse/A041_Penumbra.u6s). La runa sta nelle ossa di Beyvin,\n'
 ';   quindi chi la porta ne ha gia\' trovato la tomba: nessuno spoiler.\n'
 ';   Col bit 1 acceso, "rune,care", "penu" e "beyv" hanno una risposta al passato, perche\' Aganar non parli di\n'
 ';   Beyvin come di un vivo subito dopo averlo pianto. Niente parole chiave nuove.\n',
 'A044_Nomaan': C +
 ';   R12 dopo il saluto: la Runa del Valore (244) nella compagnia, bit 1 di Nomaan, una volta sola. I due salti\n'
 ';   del saluto (primo incontro e ritorno) vanno a L900, il blocco, che poi salta a L001 come prima.\n',
 'A059_Lenora': C +
 ';   R13 dopo il saluto: la Runa della Giustizia (245) nella compagnia, bit 2 di Lenora, una volta sola. Se Lenora\n'
 ';   e\' offesa (bit 1) il saluto salta a L000 e la reazione arriva alla visita dopo.\n',
 'A060_Boskin': C +
 ';   R14 (facoltativa, D12 a) dopo il saluto: la Runa della Giustizia (245) nella compagnia, bit 2 di Boskin, una\n'
 ';   volta sola. Finche\' Boskin non ha parlato (bit 1) il dialogo chiude prima e la reazione arriva dopo.\n',
 'A066_Gwenno': C +
 ';   R15 dopo il saluto: l\'Avatar e\' nella gilda di Selganor (bit 6 di Selganor), bit 1 di Gwenno, una volta sola.\n'
 ';   Senza "me l\'ha detto Selganor": Gwenno puo\' essere stata nella compagnia (regola 17).\n',
 'A089_Marney': C +
 ';   R17 dopo L001 (primo incontro e ritorno), prima di "What can I do for you?": la Runa della Spiritualita\' (248)\n'
 ';   nella compagnia, bit 1 di Marney, una volta sola. La runa sta nella sua cassa (forziere a 81,493). R18 (lotto\n'
 ';   R2, F6.3) andra\' subito dopo, col bit 2, e R17 dovra\' allora saltarla.\n',
 'A094_Conor': C +
 ';   R16 dopo il saluto: la Runa dell\'Umilta\' (249) nella compagnia, che Lord Antonio da\' solo a chi gli fa il nome\n'
 ';   di Conor (src/converse/A092_Antonio.u6s:62, 103-107); bit 1 di Conor, una volta sola. Il salto del primo\n'
 ';   incontro va a L900, il blocco, come il ritorno.\n',
 'B025_Gertan': C +
 ';   R32 (facoltativa, D12 a) dopo il saluto: ha meditato all\'altare della Compassione (bit 0 di 193), bit 1 di\n'
 ';   Gertan, una volta sola. Il salto del primo incontro va a L900, il blocco, come il ritorno.\n',
}

# modifiche: (riga della base, contenuto atteso, 'dopo'|'sostituisci', testo)
SPEC = {
 'A005_Lord_British': [(97, 'L008:', 'dopo', spegni(50, 3) + blk_r01() + 'L901:\n' + blk('R02', 'JUMP L900') + blk('R03')
                        + 'L900:\n')],
 'A006_Nystul': [(64, 'L001:', 'dopo', blk('R07', 'BYE'))],
 'A007_Geoffrey': [(38, 'L001:', 'dopo', spegni(30, 3) + blk('R04', 'BYE') + blk('R05', 'BYE') + blk('R06', 'BYE'))],
 'A015_Anya': [(36, 'ENDIF', 'dopo', blk('R10', 'JUMP L002') + blk('R09'))],
 'A025_Cullen': [(32, 'TEXT "\\n\\nAs he shakes your hand enthusiastically, clouds of flour fly off his clothes."', 'dopo', blk('R11', wait=True))],
 'A033_Mariah': [(7, 'ENDIF', 'dopo', blk('R08'))],
 'A039_Aganar': [(14, 'ENDIF', 'dopo', blk('R31', wait=True))],
 'A044_Nomaan': [(23, 'ENDIF', 'dopo', 'L900:\n' + blk('R12', wait=True) + '    JUMP L001\n'),
                 (22, 'JUMP L001', 'sostituisci', '    JUMP L900\n'), (16, 'JUMP L001', 'sostituisci', '    JUMP L900\n')],
 'A059_Lenora': [(20, 'ENDIF', 'dopo', blk('R13', wait=True))],
 'A060_Boskin': [(38, 'ENDIF', 'dopo', blk('R14', wait=True))],
 'A066_Gwenno': [(10, 'ENDIF', 'dopo', blk('R15', wait=True))],
 'A089_Marney': [(19, 'L001:', 'dopo', blk('R17'))],
 'A094_Conor': [(14, 'TEXT "\\"Hello, $P. It\'s good to see you again.\\""', 'dopo', 'L900:\n' + blk('R16', wait=True)),
                (12, 'JUMP L001', 'sostituisci', '    JUMP L900\n')],
 'B025_Gertan': [(16, 'TEXT "\\"Tis good to see thee again, $P.\\""', 'dopo', 'L900:\n' + blk('R32', wait=True)),
                 (14, 'JUMP L001', 'sostituisci', '    JUMP L900\n')],
}
for _v in DOPO:                 # le varianti al passato, nella riga della base dopo la quale vanno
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
    """(contesto, msgid) -> msgstr delle voci nuove della F6.2."""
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
        out.append({
            'id': rid, 'png': x['png'], 'npc': x['npc'], 'listato': 'mod/converse/%s.u6s' % x['listato'],
            'lotto': 'R1', 'facoltativa': rid in FACOLTATIVE, 'impresa': x['impresa'],
            'condizione': x['condizione'],
            'condizione_listato': (('IF %s d3:0 EQ d3:235 d3:1 FLAG LOR EVAL -> JUMP L901 (salta); poi IF %s EVAL'
                                    % (R01A, R01B)) if rid == 'R01' else
                                   x['cond'] if x['sempre'] else '%s d3:235 d3:%d FLAG d3:0 EQ LAND' % (x['cond'], x['bit'])),
            'bit_gia_detto': {'npc': x['npc'], 'bit': x['bit']},
            'ripetuta': ('a ogni visita dopo l\'impresa (D13 a, eccezione di Nystul); il bit si accende per il sito'
                         if x['sempre'] else
                         ('una volta; il bit si rispegne col karma a %d o piu\'' % (50 if x['bit'] == 3 and x['npc'] == 5 else 30))
                         if x['impresa'] == 'karma' else 'una volta sola'),
            'stato_di': ('giocatore; cio\' che dice tocca il mondo (Aganar sa che Beyvin e\' morto)'
                         if rid == 'R31' else 'giocatore'),
            'en': x['en'], 'it': x['it'], 'fonte': x['fonte'],
        })
    return out


def main():
    scrivi = '--scrivi' in sys.argv
    if '--elenco' not in sys.argv:
        dest = MOD if scrivi else os.path.join(SCRATCH, 'listati_f62')
        os.makedirs(dest, exist_ok=True)
        for sid in SPEC:
            t = applica(sid)
            p = os.path.join(dest, sid + '.u6s')
            if scrivi and os.path.exists(p):
                oggi = open(p, encoding='latin-1').read()
                if oggi != t and oggi != open(base_path(sid), encoding='latin-1').read() and '; F6.2,' not in oggi:
                    sys.exit('%s: il listato di mod/ non e\' ne\' la base ne\' il risultato: qualcuno l\'ha cambiato' % p)
            open(p, 'w', encoding='latin-1').write(t)
            print('scritto', p)
    doc = {
        'descrizione': 'F6.2, lotto R1 del «mondo si accorge di te»: le 19 reazioni delle imprese (17 e le facoltative '
                       'R14 e R32, D12 a), come stanno nei listati di mod/converse e in traduzione/dialoghi.po. '
                       'Generato da f6/prove/f62/dialoghi/reazioni_f62.py.',
        'regole': 'Ogni reazione esce al piu\' una volta per conversazione (il blocco salta oltre le altre) e una volta '
                  'sola (bit «gia\' detto» del PNG che parla), tranne R07 di Nystul, detta a ogni visita. Prima del '
                  'saluto per Lord British, Anya e Mariah (D17 a), dopo negli altri casi; Geoffrey e Nystul al posto '
                  'della loro frase di ritorno, con BYE. Niente karma, oggetti o parole chiave nuove. Dopo R31, R12, '
                  'R13, R14 e R17 le risposte che le smentirebbero hanno una variante coerente dietro lo stesso bit '
                  '(dopo_la_reazione; D18 a, allargata).',
        'reazioni': elenco(),
        'dopo_la_reazione': [{'listato': 'mod/converse/%s.u6s' % sid, 'reazione': rid, 'parole': parole,
                              'condizione': 'bit %d di %s (%d)' % (R[rid]['bit'], R[rid]['png'], R[rid]['npc']),
                              'en': en, 'it': it,
                              'nota': 'non e\' una reazione: la risposta di sempre, detta come chi ha gia\' detto %s' % rid}
                             for sid, _, _, parole, rid, _, en, it in DOPO],
    }
    json.dump(doc, open(os.path.join(QUI, 'elenco.json'), 'w'), ensure_ascii=False, indent=1)
    print('scritto', os.path.join(QUI, 'elenco.json'))


if __name__ == '__main__':
    main()
