#!/usr/bin/env python3
"""F6.1, dialoghi di Matt e delle rune: le voci nuove di traduzione/dialoghi.po.

Rifa' per il solo dialoghi.po cio' che fa `u6it.py extract` (le voci in ordine di listato, dai
listati di mod/converse dove ci sono; le traduzioni gia' presenti restano), poi scrive la
traduzione delle voci nuove della F6.1 (appendice B di mappa/studio/_lavoro/f6/missioni.md, con i
ritocchi della revisione, PROGETTO_F6.md par. 3.1, 3.2 e 8).

  python3 po_f61.py USCITA.po      scrive il catalogo in USCITA.po (non tocca traduzione/)
  python3 po_f61.py --progetto     scrive traduzione/dialoghi.po, solo se il confronto con il
                                   catalogo di oggi aggiunge le voci della F6.1 e nient'altro

Non chiama `u6it.py extract`, che riscriverebbe anche src/ e gli altri cataloghi.

Allineato il 9/10/2026 alla correzione del collaudo (../fix-dialoghi/po_fix.py, ../fix-dialoghi/LEGGIMI.txt):
le tre battute di Ariana non finiscono piu' con una domanda, e ci sono le due righe L110 di Tiberius e di
Kenneth (dopo la scena). Provato quel giorno, prima delle voci della F6.2, scrivendo in scratch e su una
copia del catalogo con --progetto: rifa' traduzione/dialoghi.po identico al byte, senza voci nuove ne'
avvisi. Per le voci della F6.1 vale quindi questo script; po_fix.py resta la registrazione di quella
correzione, e davanti al catalogo gia' corretto il suo confronto non e' piu' pulito, come deve.
"""
import os
import sys

ROOT = '/data/claude/ultima6'
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import u6conv  # noqa: E402
import u6it  # noqa: E402
import u6lib  # noqa: E402
import u6po  # noqa: E402

PO = os.path.join(ROOT, 'traduzione', 'dialoghi.po')
F61 = ('A011_Kenneth', 'A013_Ariana', 'A014_Matt', 'A015_Anya', 'A026_Tiberius', 'A076_Whitsaber')

# (contesto, msgid) -> msgstr. Le parole chiave nuove sono di al piu' 4 lettere (PROGETTO_F6.md
# par. 2.2, regola 1); le altre voci dall'appendice B, con i ritocchi della revisione (par. 8):
# Tiberius "da bambino" e il trovatore col tamburo; Anya "stupiti" e "questa non si paga";
# Whitsaber "di servirvene" e la battuta nuova della casa. Le due battute "tiratela fuori" non ci
# sono piu': con DELETE la runa esce anche dalle borse (par. 3.2).
T = {
    # --- Anya
    ('A015_Anya', '\n\n"Tiberius the healer hath tended Matt since he was a lad. If any knoweth what might be done, \'tis he."'):
        '\n\n"Tiberius, il guaritore, ha in cura Matt da quando era ragazzo. Se qualcuno sa che cosa si può fare, è lui."',
    ('A015_Anya', '\n\n"By day he keepeth his shop north of here, and of an evening he taketh his supper with us."'):
        '\n\n"Di giorno sta nella sua bottega, qui a nord; la sera viene a cena da noi."',
    ('A015_Anya', '"My Matt hath lived in silence since he was a boy. Yet he hath felt our Ariana play, and \'twas thy doing."'):
        '"Il mio Matt vive nel silenzio da quando era bambino. Eppure ha sentito suonare la nostra Ariana, e il merito è vostro."',
    ('A015_Anya', '\n\n"Now he taps out her tunes on the tables while I serve. The customers stare. I think him the happiest man in Britain."'):
        '\n\n"Adesso batte le sue melodie sui tavoli mentre servo. I clienti lo guardano stupiti. Io dico che è l\'uomo più felice di Britain."',
    ('A015_Anya', '"Thou art still trying for my Matt? Bless thee. Whatever comes of it, I\'ll not forget thy kindness."'):
        '"State ancora cercando un modo per il mio Matt? Che il cielo vi benedica. Comunque vada, non dimenticherò la vostra gentilezza."',
    ('A015_Anya', 'Anya hurries over, wiping her hands on her apron. Her eyes are red, but she is smiling.\n*\n"I saw it, $G. Mine own Matt, with his hands on that old harpsichord, and our Ariana playing for him."'):
        'Anya vi viene incontro asciugandosi le mani nel grembiule. Ha gli occhi rossi, ma sorride.\n*\n"L\'ho visto, $G. Il mio Matt, con le mani su quel vecchio clavicembalo, e la nostra Ariana che suonava per lui."',
    ('A015_Anya', '\n\n"Thou didst not find a spell. Thou didst find something better."'):
        '\n\n"Non avete trovato un incantesimo. Avete trovato qualcosa di meglio."',
    ('A015_Anya', '\n\n"And I\'ve baked thee a cake."'):
        '\n\n"E vi ho preparato una torta."',
    ('A015_Anya', '"Ah, $G! I\'ve kept thy cake for thee."'):
        '"Ah, $G! Vi ho tenuto da parte la torta."',
    ('A015_Anya', ' "But thou canst carry no more! Come back for it when thy pack is lighter."'):
        ' "Ma non riuscireste a portarla! Tornate a prenderla quando lo zaino sarà meno pieno."',
    ('A015_Anya', '\n\nShe presses the cake into your hands. "And put away thy gold. Not for this one."'):
        '\n\nVi mette la torta fra le mani. "E mettete via l\'oro: questa non si paga."',
    # --- Tiberius
    ('A026_Tiberius|parole', 'hear,deaf,matt'): 'udit,sord,sent,orec,matt,hear,deaf',
    ('A026_Tiberius', '"Matt, Anya\'s husband? A good man, and a patient one. He lost his hearing as a child."'):
        '"Matt, il marito di Anya? Un brav\'uomo, e paziente. Ha perso l\'udito da bambino."',
    ('A026_Tiberius', '"So Anya hath asked thee too." Tiberius sighs.'):
        '"Dunque Anya l\'ha chiesto anche a voi." Tiberius sospira.',
    ('A026_Tiberius', '\n\n"I have tried every spell I know upon him. I can mend wounds, purge poison, even raise the dead; but no spell in all the Compendium giveth back what was lost in childhood."'):
        '\n\n"Su di lui ho provato ogni incantesimo che conosco. So chiudere le ferite, purgare i veleni, perfino resuscitare i morti; ma nessun incantesimo del Compendio restituisce ciò che si è perso da bambini."',
    ('A026_Tiberius', '\n\n"And yet..." He rubs his chin. "One evening at the tavern, when a troubadour beat his drum, I saw Matt tap his foot in time. What the ear cannot hear, the bones may yet feel."'):
        '\n\n"Eppure..." Si gratta il mento. "Una sera alla taverna, mentre un trovatore suonava il tamburo, ho visto Matt battere il piede a tempo. Ciò che l\'orecchio non sente, forse le ossa lo sentono ancora."',
    ('A026_Tiberius', '\n\n"I am no musician. Ask the bards at the Conservatory: Kenneth knoweth more of music than any man in Britain."'):
        '\n\n"Io non sono un musicista. Chiedete ai bardi del Conservatorio: di musica Kenneth ne sa più di chiunque altro a Britain."',
    # L110, dopo la scena (bit 1 di Matt): dalla correzione del collaudo, ../fix-dialoghi/po_fix.py
    ('A026_Tiberius', '"So Matt hath felt his daughter\'s music at last." Tiberius smiles. "No spell in all the Compendium could have done that. The bards knew better than I."'):
        '"Dunque Matt ha sentito finalmente la musica di sua figlia." Tiberius sorride. "Nessun incantesimo del Compendio avrebbe potuto tanto: i bardi ne sapevano più di me."',
    # --- Kenneth
    ('A011_Kenneth|parole', 'matt,deaf,hear'): 'matt,sord,udit,sent,orec,deaf,hear',
    ('A011_Kenneth', '"Matt, Ariana\'s father? He comes to every concert she gives, and watches her hands as though he could hear them."'):
        '"Matt, il padre di Ariana? Non manca a un solo concerto della figlia, e le guarda le mani come se potesse sentirle."',
    ('A011_Kenneth', '"Tiberius sent thee? Then here is a bard\'s secret: music is not only for the ears."'):
        '"Vi manda Tiberius? Allora eccovi un segreto da bardo: la musica non è fatta solo per le orecchie."',
    ('A011_Kenneth', '\n\n"Every note is a trembling: of the string, of the wood, of the very air. Lay thy hand upon a harpsichord while it plays, and thou wilt feel each one."'):
        '\n\n"Ogni nota è un fremito: della corda, del legno, dell\'aria stessa. Posate la mano su un clavicembalo mentre suona, e le sentirete tutte, una per una."',
    ('A011_Kenneth', '\n\n"Let Matt rest his hands upon the case, and the music will run through his fingers."'):
        '\n\n"Fate che Matt posi le mani sulla cassa, e la musica gli correrà fra le dita."',
    ('A011_Kenneth', '\n\n"But mark me: \'tis not my playing he longs for. It must be @Ariana who plays for him."'):
        '\n\n"Ma badate: non è la mia musica che desidera. Per lui deve suonare @Ariana."',
    # L110, dopo la scena (bit 1 di Matt): dalla correzione del collaudo, ../fix-dialoghi/po_fix.py
    ('A011_Kenneth', '"So Ariana played for her father, and he felt every note!" Kenneth\'s eyes shine. "The bard\'s secret hath stood the test. I always said that child had a gift."'):
        '"Dunque Ariana ha suonato per suo padre, e lui ha sentito ogni nota!" A Kenneth brillano gli occhi. "Il segreto del bardo ha retto alla prova. L\'ho sempre detto, io, che quella bambina ha un dono."',
    # --- Ariana
    ('A013_Ariana|parole', 'retu'): 'rest,ripo,rend,retu',
    ('A013_Ariana|parole', 'papa,fath,dad,matt'): 'pap,padr,matt,fath,dad',
    ('A013_Ariana', '\n\n'): '',      # solo a capo: resta com'e'
    ('A013_Ariana', '"Don\'t forget: tonight at the tavern I\'m going to play for Papa!"'):
        '"Non dimenticatevelo: stasera alla taverna suono per papà!"',
    ('A013_Ariana', 'Ariana tugs at your sleeve. "Master Kenneth told me what you asked him. He says I should play the harpsichord for Papa, with Papa\'s hands on the wood, so he can feel the music."\n*\n"But I\'m not good enough yet! What if I make a mistake? What if he doesn\'t feel anything?"\n*\n"Do you really think I can do it?" '):
        'Ariana vi tira per la manica. "Il maestro Kenneth mi ha detto cosa gli avete chiesto. Dice che dovrei suonare il clavicembalo per papà, con le sue mani appoggiate sul legno, così lui sente la musica."\n*\n"Ma non sono ancora abbastanza brava! E se sbaglio? E se lui non sente niente?"\n*\n"Pensate davvero che ce la farò?" ',
    ('A013_Ariana', 'She looks down at her shoes. "Maybe when I\'m bigger."'):
        'Si guarda le scarpe. "Forse quando sarò più grande."',
    ('A013_Ariana', 'She takes a deep breath and nods, very seriously. "All right. I\'ll do it."'):
        'Fa un respiro profondo e annuisce, serissima. "Va bene. Lo farò."',
    ('A013_Ariana', '\n*\n"Now, before I lose my nerve!"'):
        '\n*\n"Adesso, prima che mi passi il coraggio!"',
    # questa, il ricordo della promessa e il riprestito della runa: come ../fix-dialoghi/po_fix.py (senza domanda)
    ('A013_Ariana', '\n*\n"Tonight, when I go to help Mama at the tavern, I\'ll play for Papa. Please come and listen!"'):
        '\n*\n"Stasera, quando vado ad aiutare la mamma alla taverna, suonerò per papà. Venite ad ascoltarmi!"',
    ('A013_Ariana', '"You came! Papa\'s here. I\'m going to play for him now."'):
        '"Eccovi! Papà è qui. Adesso suono per lui."',
    ('A013_Ariana', '\n\nAriana takes her father by the hand and leads him to the old harpsichord in the corner. She lays his palms flat upon its wooden case, and sits down to play.'):
        '\n\nAriana prende il padre per mano e lo porta al vecchio clavicembalo nell\'angolo. Gli posa i palmi aperti sulla cassa di legno, poi si siede a suonare.',
    ('A013_Ariana', "\n\nShe plays 'Stones', the first song every bard learns: slowly at first, then sure and bright."):
        "\n\nSuona 'Pietre', la prima canzone che ogni bardo impara: piano, all'inizio, poi sicura e limpida.",
    ('A013_Ariana', "\n\nFor a long moment Matt's face does not change. Then his fingers tremble against the wood, and his lips part."):
        '\n\nPer un lungo istante il volto di Matt resta immobile. Poi le sue dita tremano sul legno, e le labbra gli si schiudono.',
    ('A013_Ariana', '\n\nHe closes his eyes. His foot begins to tap, out of time at first, then with every note.'):
        '\n\nChiude gli occhi. Il piede comincia a battere, prima fuori tempo, poi a ogni nota.',
    ('A013_Ariana', '\n\nWhen the last note fades, Matt kneels and folds his daughter in his arms. Behind the bar, Anya stands with a tray forgotten in her hands, weeping.'):
        "\n\nQuando l'ultima nota si spegne, Matt si inginocchia e stringe a sé la figlia. Dietro il banco Anya è rimasta con un vassoio dimenticato fra le mani, e piange.",
    ('A013_Ariana', '\n\nMatt looks up at you. He touches his heart, then the harpsichord, then raises his open hand to you: a sign even you can understand.'):
        '\n\nMatt alza gli occhi su di voi. Si tocca il cuore, poi il clavicembalo, poi vi tende la mano aperta: un segno che capite anche voi.',
    ('A013_Ariana', '\n\nAriana wipes her eyes and grins at you. "He felt it! He felt my music!"'):
        '\n\nAriana si asciuga gli occhi e vi sorride. "L\'ha sentita! Ha sentito la mia musica!"',
    ('A013_Ariana', ' "And you heard me too, like you promised, now that I\'m a little older."'):
        ' "E mi avete sentita anche voi, come avevate promesso, ora che sono un po\' più grande."',
    ('A013_Ariana', '"Papa taps my songs on the tables now. Mama says it drives the customers mad, but she\'s smiling when she says it."'):
        '"Adesso papà batte le mie canzoni sui tavoli. La mamma dice che fa impazzire i clienti, ma quando lo dice sorride."',
    ('A013_Ariana', '"Papa can\'t hear. But he always watches me when I play."'):
        '"Papà non sente. Però quando suono mi guarda sempre."',
    ('A013_Ariana', '"You still have the rune! Are you done with it now?" '):
        '"Avete ancora la runa! Avete finito di usarla?" ',
    ('A013_Ariana', '"Okay. But take good care of it!"'):
        '"Va bene. Ma trattatela con cura!"',
    ('A013_Ariana', 'She takes the rune in both hands and tucks it carefully back into her pocket. "Thank you for bringing it back. Mama says a borrowed thing should always come home."'):
        'Prende la runa con tutte e due le mani e la rimette con cura in tasca. "Grazie di averla riportata. La mamma dice che le cose prese in prestito devono sempre tornare a casa."',
    ('A013_Ariana', '"I\'m looking after the Rune of Compassion again. Do you need it?" '):
        '"Adesso la Runa della Compassione la custodisco di nuovo io. Vi serve ancora?" ',
    ('A013_Ariana', '"Okay. I\'ll keep it safe."'):
        '"Va bene. La tengo al sicuro io."',
    ('A013_Ariana', '"Here. Don\'t forget to bring it back when you\'re done!"'):
        '"Ecco. Non dimenticate di riportarmela quando avete finito!"',
    # --- Matt
    ('A014_Matt', "Matt's face lights up when he sees you. He drums a few notes of Ariana's song on the table, lays his hand over his heart, and bows his head to you.\n"):
        'A vedervi, il volto di Matt si illumina. Batte sul tavolo qualche nota della canzone di Ariana, si posa una mano sul cuore e china il capo davanti a voi.\n',
    # --- Whitsaber
    ('A076_Whitsaber|parole', 'retu'): 'rest,ripo,rend,retu',
    ('A076_Whitsaber', '"Ah, the Rune of Honor! Hast thou finished thy business with it, Avatar?" '):
        '"Ah, la Runa dell\'Onore! Avete finito di servirvene, Avatar?" ',
    ('A076_Whitsaber', '"Then keep it as long as thy quest requires. Trinsic knows thou wilt return it."'):
        '"Allora tenetela finché la vostra impresa lo richiede. Trinsic sa che la riporterete."',
    ('A076_Whitsaber', 'He takes the rune with a little bow. "Thou hast done the honorable thing, as I knew thou wouldst!"'):
        'Prende la runa con un piccolo inchino. "Avete fatto la cosa onorevole, come sapevo che avreste fatto!"',
    ('A076_Whitsaber', '\n\n"It shall stay in my house for now, ready for thee: who knows when the Avatar may need it again?"'):
        '\n\n"Per ora resta in casa mia, pronta per voi: chissà quando l\'Avatar ne avrà di nuovo bisogno."',
    ('A076_Whitsaber', '"The Rune of Honor is safe in my keeping. Dost thou need it again?" '):
        '"La Runa dell\'Onore è al sicuro presso di me. Vi serve di nuovo?" ',
    ('A076_Whitsaber', '"Then it stays with me."'):
        '"Allora resta con me."',
    ('A076_Whitsaber', '"Thou art carrying too much, Avatar. Lighten thy load and come back for it."'):
        '"Portate troppo peso, Avatar. Alleggeritevi e tornate a prenderla."',
    ('A076_Whitsaber', '"Take it, with Trinsic\'s blessing, and bring it home when thou art done."'):
        '"Prendetela, con la benedizione di Trinsic, e riportatela a casa quando avrete finito."',
}


def estrai():
    """Le voci dei dialoghi come le scrive `u6it.py extract` (cmd_extract, solo dialoghi.po)."""
    conv = []
    for letter, k, raw in u6it.converse_items():
        if raw is None:
            continue
        s, _ = u6lib.unpack_converse(raw)
        sc = u6conv.parse(s)
        sid = u6it.script_id(letter, k, sc)
        modpath = os.path.join(u6it.MOD, 'converse', sid + '.u6s')
        if os.path.exists(modpath):
            sc = u6conv.from_listing(open(modpath, encoding='latin-1').read())
        for ctxt, text, com in u6it.converse_units(sid, sc):
            conv.append(u6po.Entry(ctxt, u6it.dec(text), comments=[com] if com else []))
    return u6it.dedup(conv)


def main():
    progetto = '--progetto' in sys.argv
    out = PO if progetto else (sys.argv[1] if len(sys.argv) > 1 else None)
    if not out:
        sys.exit(__doc__)
    old = u6po.read(PO)
    entries = estrai()
    nuove, mancano, ritradotte = [], [], []
    for e in entries:
        o = old.get((e.ctxt, e.msgid))
        if o:                                   # come po_merge: la traduzione presente resta
            e.msgstr, e.flags = o.msgstr, o.flags
            e.comments += [c for c in o.comments if c not in e.comments and c.startswith(u6it.MANUAL_NOTES)]
            if (e.ctxt, e.msgid) in T and o.msgstr != T[(e.ctxt, e.msgid)]:
                ritradotte.append(e)
            continue
        nuove.append(e)
        if (e.ctxt, e.msgid) in T:
            e.msgstr = T[(e.ctxt, e.msgid)]
        else:
            mancano.append(e)
    chiavi = {(e.ctxt, e.msgid) for e in entries}
    tolte = [k for k in old if k not in chiavi]
    inutili = [k for k in T if k not in chiavi]
    fuori = [e for e in nuove if e.ctxt.split('|')[0] not in F61]
    print('voci nel catalogo: %d (prima %d)' % (len(entries), len(old)))
    print('voci nuove: %d, di cui fuori dalla F6.1: %d' % (len(nuove), len(fuori)))
    for e in nuove:
        print('  +', e.ctxt, repr(e.msgid[:70]))
    for e in mancano:
        print('  SENZA TRADUZIONE', e.ctxt, repr(e.msgid[:70]))
    for k in tolte:
        print('  TOLTA (non piu\' in nessun listato)', k[0], repr(k[1][:70]))
    for k in inutili:
        print('  TRADUZIONE SENZA VOCE', k[0], repr(k[1][:70]))
    for e in ritradotte:
        print('  GIA\' PRESENTE CON UN\'ALTRA TRADUZIONE', e.ctxt, repr(e.msgid[:70]))
    if progetto and (fuori or tolte or inutili or ritradotte or [e for e in mancano if e.msgid.strip()]):
        sys.exit('non scrivo traduzione/dialoghi.po: il confronto non e\' pulito')
    u6po.write(out, entries, 'CONVERSE.A CONVERSE.B')
    print('scritto', out)


if __name__ == '__main__':
    main()
