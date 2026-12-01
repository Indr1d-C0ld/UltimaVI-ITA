#!/usr/bin/env python3
"""F6.4, dialoghi seconda meta': i testi nuovi dei listati (inglese, come in mod/converse) e la loro traduzione al
"voi" (traduzione/dialoghi.po). Una tabella sola, letta da po_f64b.py (le voci del .po) e da elenco_f64b.py
(l'elenco per il sito).

Ogni voce: (listato, tipo, inglese, italiano, nota). tipo = '' per le battute, 'parole' per le parole chiave,
'tasti' per i tasti di una domanda si'/no. Il contesto del .po e' listato oppure listato|tipo, come lo scrive
`u6it.py extract`. Le battute rispettano il glossario (traduzione/glossario.md): il "voi", nessun participio che fissi
il genere dell'Avatar, "E'" al posto della E maiuscola accentata, tre punti; Boskin parla il romanesco leggero della
sua traduzione.
"""

TESTI = [
    # --- Manrel: i fiori per Beyvin (f6/fili.md par. 4.3; D22 a)
    ('A040_Manrel', '', '"Thank you again for the flowers you left for Beyvin."',
     '"Grazie ancora per i fiori che avete lasciato a Beyvin."',
     'fiori gia\' consegnati con la prova (bit 1)'),
    ('A040_Manrel', '', '"I see you still have flowers with you. Leave them at his tomb when you can; that\'s all I ask."',
     '"Vedo che avete ancora dei fiori con voi. Lasciateli sulla sua tomba quando potete: è tutto ciò che vi chiedo."',
     'dei fiori (139) nella compagnia: nessuna domanda, nessuna penalita\' (D22 a; IT dalla revisione, f6/critica_fedelta.md:163)'),
    ('A040_Manrel', '', '\n\n"Did you leave them at his tomb?" ',
     '\n\n"Li avete lasciati sulla sua tomba?" ',
     'la domanda, senza fiori nella compagnia, dopo la riga originale "I hope you got a chance to deliver the @flowers."'),
    ('A040_Manrel', '', '"When you go, leave them for me. That\'s all I ask."',
     '"Quando ci andrete, lasciateli per me. E\' tutto ciò che vi chiedo."',
     'al no'),
    ('A040_Manrel', '', '"Then you\'ve seen him..."',
     '"Allora l\'avete visto..."',
     'al si\', con la Runa dell\'Onesta\' (242) nella compagnia: SETF 1, +2'),
    ('A040_Manrel', '', '\n\n"He\'d have liked daffodils better, but thank you."',
     '\n\n"Avrebbe preferito i narcisi, ma grazie."',
     'segue'),
    ('A040_Manrel', '', '"I hope so."',
     '"Lo spero."',
     'al si\', senza la runa: niente karma, la domanda torna'),

    # --- Penumbra: il saluto per Karina (f6/fili.md par. 4.6)
    ('A041_Penumbra', 'parole', 'kari,sist', 'kari,sore,sist', 'parola nuova (f6/fili.md:206)'),
    ('A041_Penumbra', '', '"Karina... I see her dancing in my visions. Tell her I am well, and that I think of her."',
     '"Karina... La vedo danzare nelle mie visioni. Ditele che sto bene, e che penso a lei."',
     'SETF 4'),

    # --- Karina: le due sorelle (f6/fili.md par. 4.6; D23 a)
    ('B035_Karina', '', '\nYou give her Penumbra\'s message: she is well, and she thinks of her sister.',
     '\nLe riferite il messaggio di Penumbra: sta bene, e pensa a lei.',
     'al si\', con il bit 4 di Penumbra e il bit 1 di Karina spento: +2, SETF 1'),
    ('B035_Karina', '', '\n\n"She thinks of me..." Her eyes fill with tears, and she throws her arms around you. "Thank you! Now I know she hasn\'t forgotten me."',
     '\n\n"Pensa a me..." Le si riempiono gli occhi di lacrime, e vi getta le braccia al collo. "Grazie! Adesso so che non mi ha dimenticata."',
     'segue'),
    ('B035_Karina', '', '\nShe looks at you, hurt. "You haven\'t even met her, have you?"',
     '\nVi guarda, ferita. "Voi non l\'avete nemmeno incontrata, vero?"',
     'al si\', senza il bit 0 di Penumbra: -2 a ogni bugia'),

    # --- Sylaina: la carta di Nathaniel (f6/fili.md par. 4.4; D24 a)
    ('B048_Sylaina', '', '"Fancy that: Nathaniel\'s old chart really did lead to a treasure. Thank you for telling me, $G."',
     '"Pensate un po\': la vecchia carta di Nathaniel portava davvero a un tesoro. Grazie di avermelo detto, $G."',
     'dopo la verita\' (bit 1), a "pira,map" e a "trea,teso"'),
    ('B048_Sylaina', 'parole', 'trea,teso', 'teso,trea', 'parola nuova (f6/fili.md:163)'),
    ('B048_Sylaina', '', '"Treasure? What treasure?"',
     '"Un tesoro? Quale tesoro?"',
     'a "trea,teso" col tesoro trovato, prima della verita\''),
    ('B048_Sylaina', '', '\n\nYou tell her where her husband\'s chart led: to Captain Hawkins\' buried treasure.',
     '\n\nLe raccontate dove portava la carta di suo marito: al tesoro sepolto del Capitano Hawkins.',
     'la verita\' (L009)'),
    ('B048_Sylaina', '', '\n\n"So the old scoundrel told me the truth, for once." She laughs, then her eyes mist over.',
     '\n\n"Allora quel vecchio furfante, una volta tanto, mi aveva detto la verità." Ride, poi le si velano gli occhi.',
     'segue ("scoundrel" = "furfante", come a src/converse/B048_Sylaina.u6s:37)'),
    ('B048_Sylaina', '', '\n\n"Sionnach says I should stop living on memories. Perhaps he\'s right."',
     '\n\n"Sionnach dice che dovrei smettere di vivere di ricordi. Forse ha ragione."',
     'segue: SETF 1, +5'),
    ('B048_Sylaina', '', '\n\nDo you give her a share of the gold? ',
     '\n\nLe date una parte dell\'oro? ',
     'il dono (L010), senza karma'),
    ('B048_Sylaina', 'tasti', 'yn', 'sny', 'la domanda del dono'),
    ('B048_Sylaina', 'parole', 'n', 'n', 'la domanda del dono'),
    ('B048_Sylaina', 'parole', 'y', 's,y', 'la domanda del dono'),
    ('B048_Sylaina', '', '\nHow much do you give her? ',
     '\nQuanto oro le date? ',
     'il dono: l\'oro lo paga l\'Avatar (correzione dopo il collaudo: con «Quanto le date? », 16 colonne su 17, '
     'la somma si spezzava su due righe; f64/fix-dialoghi)'),
    ('B048_Sylaina', '', 'You don\'t have that much.',
     'Non avete tutto quel denaro.',
     'piu\' oro di quanto ne abbia l\'Avatar'),
    ('B048_Sylaina', '', '"Thank you, $G. I\'ll buy myself a new locket."',
     '"Grazie, $G. Mi comprerò un medaglione nuovo."',
     'dopo il dono'),

    # --- de Hugh: il demone del deserto (f6/fili.md par. 4.5; D21 a)
    ('B058_de_Hugh', '', '"I have given up the hunt. My blade needs a worthier foe."',
     '"Ho rinunciato alla caccia. La mia spada merita un nemico più degno."',
     'dopo la rinuncia (bit 1), a "army,warr,acco" e "demo,daem,kill,sin,\'vra,vraa"'),
    ('B058_de_Hugh', '', '\n\nYou tell him of Sin\'Vraal: a gargoyle who cannot fly, who fled a life of slavery among his own kind and lives alone in the desert.',
     '\n\nGli raccontate di Sin\'Vraal: un gargoyle che non sa volare, fuggito da una vita da schiavo fra i suoi simili, che vive solo nel deserto.',
     'L002, con il bit 0 di Sin\'Vraal (senza il pirata e le formiche: revisione L6)'),
    ('B058_de_Hugh', '', '\n\n"A runaway slave, alone among the anthills..." He falls silent for a long while.',
     '\n\n"Uno schiavo fuggiasco, solo fra i formicai..." Resta a lungo in silenzio.',
     'segue'),
    ('B058_de_Hugh', '', '\n\n"And I would have marched an army against him, to make my name. There is no glory in that. I shall find another deed worthy of note."',
     '\n\n"E io avrei guidato un esercito contro di lui, per farmi un nome. Non c\'è gloria in questo. Troverò un\'altra impresa degna di nota."',
     'segue: SETF 1, +2'),

    # --- Koranada: lo nota (f6/fili.md par. 4.5)
    ('B060_Koranada', '', '"I hear from de Hugh that he has given up his hunt for the gargoyle of the desert. To stay one\'s hand can take more courage than to strike."',
     '"Mi dice de Hugh che ha rinunciato alla caccia al gargoyle del deserto. Trattenere la mano può richiedere più coraggio che colpire."',
     'a "cour,brav" con il bit 1 di de Hugh'),
    ('B060_Koranada', '', '\n\n"Perhaps he has begun to learn."',
     '\n\n"Forse ha cominciato a imparare."',
     'segue'),

    # --- Lenora: «liberare» dopo R13 (decisione del 9/10/2026)
    ('A059_Lenora', '', '"Free the thief? Never! The rune is found again, and he shall answer for his crime all the same."',
     '"Liberare il ladro? Mai! La runa è ritrovata, ma lui risponderà comunque del suo crimine."',
     'variante dopo R13 (bit 2) a "rele,deal,let,free,..."'),

    # --- Boskin: «bugia» e «andare» dopo R14 (decisione del 9/10/2026)
    ('A060_Boskin', '', '\n\n"Anyway, you\'ve got the rune now. Just don\'t go givin\' it back to them pompous blighters, eh?"',
     '\n\n"Tanto, mo\' la runa ce l\'avete voi. Basta che nun la ridate a \'sti palloni gonfiati, eh?"',
     'variante dopo R14 (bit 2) a "know,lie,...", dopo le due righe originali della confessione; niente L002'),
    ('A060_Boskin', '', '"Let me go? With the rune already in your \'ands, I ain\'t got nothin\' left to bargain with."',
     '"Lasciamme andà? Co\' la runa già in mano vostra, nun c\'ho più niente da barattà."',
     'variante dopo R14 (bit 2) a "rele,let,free,go,...": niente domanda, niente L003 col -5'),
    ('A060_Boskin', '', '\n\n"Put in a good word for me with \'Er Ladyship, will you, $G?"',
     '\n\n"Mettete \'na bona parola pe\' me co\' Sua Signoria, eh, $G?"',
     'segue'),
]


def ctxt(listato, tipo):
    return listato + ('|' + tipo if tipo else '')


def traduzioni():
    """(contesto, msgid) -> msgstr delle voci nuove."""
    return {(ctxt(l, t), en): it for l, t, en, it, _ in TESTI}


LISTATI = sorted({l for l, *_ in TESTI})
