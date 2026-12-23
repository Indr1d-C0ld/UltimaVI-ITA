#!/usr/bin/env python3
"""La Biblioteca dell'Avatar (onda 2, sessione BIBLIOTECA; audit del 15/12/2026, RAPPORTO.md «Profondità» 9 e
contenuti.md proposte 5, 10, 13): scrive mappa/web/dati/biblioteca.json, i dati fissi della pagina biblioteca.php, e
(onda 4, analisi del 22/12/2026, contenuti.md proposte 8 e 9) mappa/web/dati/cronologia.json, quelli della Cronologia di
Britannia, che la pagina non scarica: li compone l'API secondo lo spoiler.

    python3 mappa/strumenti/genera_biblioteca.py            scrive il file (e controlla le voci, vedi sotto)
    python3 mappa/strumenti/genera_biblioteca.py --controlla controlla soltanto: esce con 1 se qualcosa non torna

Che cosa c'e' nel file:
  testi      i 128 testi di libri.json (chiave: il numero del testo, quello dell'evento 'lettura' e del cubo
             'letture'; in_cima: il Codex, che la pagina mette prima di tutto), ognuno col tipo (libro, pergamena, insegna, insegna gargoyle, lapide, quadro), il titolo, il
             luogo dove stanno (il primo, come la zona del cronista: le citta' a 80 caselle, gli altri luoghi a 20, il
             recinto del castello prima; sotto terra l'ingresso piu' vicino di ingressi.json) e quanti ce ne sono
  tipi       l'ordine e il nome dei tipi, con la tessera
  taccuino   i mantra delle otto virtu', le tre sillabe delle statue, le parole gargoyle tradotte, le «burle»; ogni
             voce dice da che cosa si riconosce: una riga di una conversazione registrata (fonti: npc, cerca/regex) o
             un testo letto (libro)
  canzoni    le canzoni e le rime dei personaggi: dove comincia (inizio) e dove finisce (fine) nella conversazione
  strumenti  i numeri degli strumenti del gioco con la tessera (i nomi li da' nomi_oggetti.json)
  collezioni le raccolte di testi (le lapidi di Beth, la Galleria, le Cripte, le vie, i libri del Lycaeum): id, titolo,
             sotto (una riga), uno e tanti (come si chiama un pezzo), tessera, testi (i numeri, nell'ordine delle
             caselle), traguardo (l'id in catalogo.json, che chiede gli stessi testi: lo controlla questo script)

Che cosa c'e' in cronologia.json: ere, nell'ordine della storia; ognuna con id, titolo, testi (i libri che la
raccontano), voci (chi la ricorda: npc, luogo, inizio e fine della battuta, come le canzoni; nome solo se non e' quello
dell'album: le statue) e nota (gioco, anno, testo:
il legame con gli altri Ultima, separato dalle parole del gioco); una nota anche sulle voci e, in note_testi, sui libri
che ne hanno bisogno. Le fonti delle note sono scritte qui sotto, accanto a ERE.

Come si riconosce una riga (lo fa inc/api_biblioteca.php, sulle conversazioni della partita): il testo della riga (non
dell'Avatar) reso «piano» (minuscolo, senza accenti) e poi con ogni carattere che non e' lettera o cifra diventato uno
spazio; 'cerca' e' una frase resa allo stesso modo, che deve starci dentro come parole intere. 'regex' invece si prova
sul testo solo piano (con la punteggiatura): serve alle sillabe delle statue («Un....»), che come parola sola
starebbero in mille righe. Le frasi si scrivono come le dice il gioco in italiano (traduzione/dialoghi.po): questo
script controlla che ognuna si trovi in una battuta del copione di quel personaggio (il campo 'dialogo' di album.json),
cosi' una traduzione rivista che cambia la battuta si vede qui e non sulla pagina. I segnaposto del copione ($G, $P,
$Z, $0...) e le parole chiave (@) non vanno nelle frasi.

Spoiler (la pagina, COMPONENTI.md §5): ogni voce si mostra intera solo quando la partita l'ha letta o sentita; con
«Tutto» si vedono anche le altre, spente, senza il testo delle canzoni (che qui non c'e').
"""
import json
import math
import os
import re
import sys
import unicodedata

QUI = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(QUI, '..', 'web')
DATI = os.path.join(WEB, 'dati')
ROOT = os.path.join(QUI, '..', '..')
DIALOGHI = os.path.join(ROOT, 'traduzione', 'dialoghi.po')
sys.path.insert(0, os.path.join(ROOT, 'tools'))

# --- i tipi -----------------------------------------------------------------------------------------------------
# il nome dell'oggetto (oggetti_N.json, 'n') -> tipo; tipi: chiave -> nome, tessera (assets/u6/icone.json)
TIPO_DI = {'libro': 'libro', 'Codex': 'libro', 'Libro dei Cerchi': 'libro', 'pergamena': 'pergamena',
           'insegna': 'insegna', 'insegna gargoyle': 'gargoyle', 'lapide': 'lapide', 'croce': 'lapide', 'quadro': 'quadro'}
TIPI = [
    {'id': 'libro', 'nome': 'Libri', 'uno': 'libro', 'tessera': 690},
    {'id': 'pergamena', 'nome': 'Pergamene e lettere', 'uno': 'pergamena', 'tessera': 691},
    {'id': 'insegna', 'nome': 'Insegne e cartelli', 'uno': 'insegna', 'tessera': 1184},       # il monolito
    {'id': 'gargoyle', 'nome': 'Scritte gargoyle', 'uno': 'scritta gargoyle', 'tessera': 618},  # il vocabolario
    {'id': 'lapide', 'nome': 'Lapidi e croci', 'uno': 'lapide', 'tessera': 892},
    {'id': 'quadro', 'nome': 'Quadri', 'uno': 'quadro', 'tessera': 678},
]
# i testi che nel mondo non stanno da nessuna parte: si ricevono da un personaggio (il luogo non si dice: sarebbe
# un'anticipazione, e chi li ha letti sa da chi li ha avuti)
FUORI_DAL_MONDO = {120: 'pergamena', 122: 'pergamena'}
# i testi in cima allo scaffale, in ogni ordine (contenuti.md, proposta 10): il Codex
IN_CIMA = {127}
# i titoli che la prima riga non da' (il testo del Codex comincia a meta' frase)
TITOLI = {127: 'Le pagine aperte del Codex'}
# le scritte: tra < > e' nel font del gioco, runico (maiuscole) o gargoyle (minuscole); &...& e' la traduzione che
# la segue (app.js, testoLibro). Il libro con qualita' 0 mostra il testo 126 (u6_usecode.cpp, look_sign).

# come Cronista.zona() e api.php luogo_vicino(): il castello prima, poi la zona piu' vicina in proporzione al raggio
CITTA = ['Britain', 'Trinsic', 'Yew', 'Minoc', 'Moonglow', 'Jhelom', 'Skara Brae', 'New Magincia', "Buc's Den",
         'Cove', 'Paws', "Serpent's Hold"]
CASTELLO = ('Castello di Lord British', 281, 336, 333, 391)
# in superficie, fuori da ogni zona: il luogo piu' vicino fino al doppio del suo raggio («presso»); oltre, nessuno
LONTANO = 2
# sotto terra (livelli 1-4) le coordinate non sono quelle della superficie: l'ingresso il cui arrivo sta sullo
# stesso livello a meno di RAGGIO_INGRESSO caselle; la biblioteca sotto il Lycaeum (i libri 58-76, su quattro piani,
# vicini all'arrivo delle Cripte di Moonglow) e le cripte (livello 2, sotto l'arrivo) hanno un riquadro loro. Oltre: «Nei sotterranei». Nella Terra dei
# Gargoyle (livello 5) i luoghi di luoghi.json, se no la Terra stessa.
RAGGIO_INGRESSO = 40
RIQUADRI = [('Biblioteca del Lycaeum', (1, 4), 195, 88, 240, 126), ('Cripte di Moonglow', (2, 2), 205, 135, 235, 165)]
SOTTO = 'Nei sotterranei'
GARGOYLE = 'Terra dei Gargoyle'
# le parole delle scritte gargoyle che vanno nel glossario del Taccuino: al piu' tante parole (le pagine dei libri
# gargoyle, lunghe, restano nella Biblioteca)
PAROLE_GLOSSARIO = 8

# --- il taccuino --------------------------------------------------------------------------------------------------
# I mantra: le otto virtu' nell'ordine degli altari (192-199, B093-B100) e delle rune (campo_runa 0-7). 'fonti': chi
# lo dice in una conversazione; 'libri': i testi che lo scrivono. La pagina dice anche se il mantra e' stato
# pronunciato a un santuario (memoria 'meditati' del cronista, usi campo_runa).
MANTRA = [
    {'id': 'onesta', 'virtu': 'Onestà', 'mantra': 'ahm', 'altare': 192, 'runa': 0, 'tessera': 872,
     'fonti': [{'npc': 41, 'cerca': 'la parola che cercate e ahm'}]},
    {'id': 'compassione', 'virtu': 'Compassione', 'mantra': 'mu', 'altare': 193, 'runa': 1, 'tessera': 873,
     'fonti': [{'npc': 12, 'cerca': 'il mantra della compassione e mu'},
               {'npc': 11, 'cerca': 'non so che cosa significhi mu', 'nota': 'senza saperne il senso'}]},
    {'id': 'valore', 'virtu': 'Valore', 'mantra': 'ra', 'altare': 194, 'runa': 2, 'tessera': 874,
     'fonti': [{'npc': 49, 'cerca': 'cantate ra amici miei', 'nota': 'nella sua canzone'}]},
    {'id': 'giustizia', 'virtu': 'Giustizia', 'mantra': 'beh', 'altare': 195, 'runa': 3, 'tessera': 875,
     'fonti': [{'npc': 59, 'cerca': 'il mantra della giustizia e beh'}]},
    {'id': 'sacrificio', 'virtu': 'Sacrificio', 'mantra': 'cah', 'altare': 196, 'runa': 4, 'tessera': 876,
     'fonti': [{'npc': 65, 'cerca': 'questa e la parola del sacrificio'}]},
    {'id': 'onore', 'virtu': 'Onore', 'mantra': 'summ', 'altare': 197, 'runa': 5, 'tessera': 877,
     'fonti': [{'npc': 76, 'cerca': 'ora ricordo summ'}]},
    {'id': 'spiritualita', 'virtu': 'Spiritualità', 'mantra': 'om', 'altare': 198, 'runa': 6, 'tessera': 878,
     'fonti': [], 'libri': [126]},
    {'id': 'umilta', 'virtu': 'Umiltà', 'mantra': 'lum', 'altare': 199, 'runa': 7, 'tessera': 879,
     'fonti': [{'npc': 94, 'cerca': 'il mantra dell umilta e lum'},
               {'npc': 98, 'cerca': 'lum sia un mantra efficacissimo'}]},
]
# le sillabe dei tre principi gargoyle: le statue di Mondain, Minax ed Exodus le dicono e fanno ripetere
# (B090-B092: «Ripetete dopo di me il Mantra del Controllo. Un....»). Unite sono il Mantra della Singolarita', che la
# pagina scrive solo a passo 'sacra_missione/mantra' compiuto (o con «Tutto»): metterle insieme tocca al giocatore.
SILLABE = [
    {'id': 'controllo', 'principio': 'Controllo', 'sillaba': 'Un', 'fonti': [{'npc': 189, 'regex': r'^\s*un\.\.\.\.'}]},
    {'id': 'passione', 'principio': 'Passione', 'sillaba': 'Or', 'fonti': [{'npc': 190, 'regex': r'^\s*or\.\.\.\.'}]},
    {'id': 'diligenza', 'principio': 'Diligenza', 'sillaba': 'Us', 'fonti': [{'npc': 191, 'regex': r'^\s*us\.\.\.\.'}]},
]
SINGOLARITA = {'mantra': 'Unorus', 'passo': ['sacra_missione', 'mantra']}
# le parole gargoyle che un personaggio traduce (quelle delle insegne e dei libri le ricava parole_scritte())
PAROLE_DETTE = [
    {'id': 'beh_lem', 'gargoyle': 'Beh Lem', 'traduzione': 'soltanto uno',
     'fonti': [{'npc': 164, 'cerca': 'essere chiamato beh lem che significa soltanto uno'}]},
]
# mantra falsi, confusi e per burla: chi li dice e perche' non vanno pronunciati ai santuari
BURLE = [
    {'id': 'ariana', 'parola': 'mo, om, mu, um', 'spiega': 'Ariana non si ricorda il Mantra della Compassione',
     'fonti': [{'npc': 13, 'cerca': 'o forse era om'}]},
    {'id': 'mul', 'parola': 'mul', 'spiega': 'il «mantra dell’orgoglio», detto da un mendicante a Van Kellian',
     'fonti': [{'npc': 46, 'cerca': 'il mantra dell orgoglio e mul'}]},
    {'id': 'libro_perduto', 'parola': 'Spam, Meow, Zowie…', 'spiega': 'fra i mantra veri del Libro perduto dei mantra',
     'libri': [76]},
]

# --- il canzoniere ------------------------------------------------------------------------------------------------
# inizio: la prima riga della canzone (cerca, come sopra); fine: l'ultima (se manca, fino alla prossima domanda
# dell'Avatar). La pagina mostra le righe come la partita le ha registrate, non questo file.
CANZONI = [
    {'id': 'culham', 'titolo': 'Cantate «ra»', 'npc': 49, 'luogo': 'Jhelom',
     'inizio': 'pareva una salita da niente', 'fine': 'cantate ra amici miei cantate ra', 'ultima': True},
    {'id': 'lazeena_santuario', 'titolo': 'La rima della riva', 'npc': 19, 'luogo': 'Cove',
     'inizio': 'a sud di loch lake e a nord della marina', 'fine': 'lezzo mette in fuga ogni uomo del mondo'},
    {'id': 'lazeena_olandese', 'titolo': 'La canzone dell’Olandese', 'npc': 19, 'luogo': 'Cove',
     'inizio': 'l olandese era una nave immensa', 'fine': 'giunse a riposare e mai piu salpera'},
    {'id': 'lazeena_vive', 'titolo': 'Vive!', 'npc': 19, 'luogo': 'Cove',
     'inizio': 'vive a cove giace dal dolore piegato', 'fine': 'e insieme a me di nuovo cantera'},
    {'id': 'mandrake', 'titolo': 'Il drago, il porcospino e la zingarella', 'npc': 180, 'luogo': 'Buccaneer’s Den',
     'inizio': 'il drago e un tipo squamoso e fiero', 'fine': 'che splendida giornata di sole qui'},
    {'id': 'van_kellian_dama', 'titolo': 'La mia dama', 'npc': 46, 'luogo': 'Jhelom',
     'inizio': 'va il mondo tutto sottosopra', 'fine': 'canta ho eyo he hum'},
    {'id': 'van_kellian_sospiro', 'titolo': 'Per lei sospiro', 'npc': 46, 'luogo': 'Jhelom',
     'inizio': 'benche disdegni di parlarmi'},
    {'id': 'sionnach_virtuosa', 'titolo': 'La ballata della Virtuosa', 'npc': 179, 'luogo': 'Buccaneer’s Den',
     'inizio': 'un uomo del sud da serpent s hold', 'fine': 'sulla riva del loch lake la virtuosa giace'},
    {'id': 'sionnach_tamburo', 'titolo': 'Il richiamo di battaglia', 'npc': 179, 'luogo': 'Buccaneer’s Den',
     'inizio': 'suona cosi rum te tum', 'fine': 'questo e un richiamo di battaglia'},
    {'id': 'pietre', 'titolo': 'Pietre', 'npc': 66, 'luogo': 'Yew', 'pietre': True,
     'inizio': 'nella notazione numerica corrente fa cosi'},
    {'id': 'kenneth', 'titolo': 'Una deliziosa melodia', 'npc': 11, 'luogo': 'Britain', 'melodia': True,
     'inizio': 'kenneth suona per voi una deliziosa melodia'},
]
# «Pietre» come la suona il gioco: i tasti 0-9 dello strumento (METRICHE.md, A064_Selganor.u6s:150-157)
PIETRE = '6 7 8 9 8 7 8 7 6 7 6 5 3'
# gli strumenti del gioco (use_instrument di u6_usecode.cpp, l'evento 'uso' 'strumento'): oggetto -> tessera nel
# foglio ridotto (flauto di Pan, clavicembalo, arpa, liuto, xilofono)
STRUMENTI = [{'obj': 153, 'tessera': 692}, {'obj': 156, 'tessera': 695}, {'obj': 157, 'tessera': 696},
             {'obj': 158, 'tessera': 697}, {'obj': 296, 'tessera': 1023}]


# --- le collezioni (onda 4) -----------------------------------------------------------------------------------------
# le caselle sono nell'ordine in cui le cose stanno nel mondo; 'dove': il luogo di tutti i testi, che controlla() verifica
COLLEZIONI = [
    {'id': 'beth', 'titolo': 'Le cinque nozze di Beth', 'sotto': 'Cinque lapidi in fila e una a parte, in un cimitero di Britain.',
     'uno': 'lapide', 'tanti': 'lapidi', 'tessera': 892, 'testi': [89, 90, 91, 92, 93, 94], 'traguardo': 'nozze_di_beth',
     'dove': 'Britain'},
    {'id': 'galleria', 'titolo': 'La Galleria', 'sotto': 'I dipinti appesi in Britannia, dal regio museo al castello di Lord British.',
     'uno': 'dipinto', 'tanti': 'dipinti', 'tessera': 678, 'testi': list(range(95, 105)), 'traguardo': 'galleria_di_britannia'},
    {'id': 'cripte', 'titolo': 'Le Cripte di Moonglow', 'sotto': 'Nove cripte sotto Moonglow, ognuna col suo nome.',
     'uno': 'cripta', 'tanti': 'cripte', 'tessera': 1240, 'testi': list(range(13, 22)), 'traguardo': 'cripte_di_moonglow',
     'dove': 'Cripte di Moonglow'},
    # 41 e 42 (Cordaio e Filatore, a Paws) sono insegne di bottega, non strade: restano fuori
    {'id': 'vie', 'titolo': 'Le vie di Britannia', 'sotto': 'I nomi delle strade, sulle insegne in rune: cinque a Britain, le altre due più lontano.',
     'uno': 'via', 'tanti': 'vie', 'tessera': 1240, 'testi': [36, 37, 38, 39, 40, 43, 44], 'traguardo': 'vie_di_britannia'},
    {'id': 'lycaeum', 'titolo': 'Gli scaffali del Lycaeum', 'sotto': 'I libri della grande biblioteca, sui suoi quattro piani.',
     'uno': 'libro', 'tanti': 'libri', 'tessera': 690, 'testi': list(range(58, 77)), 'traguardo': 'bibliotecario_del_lycaeum',
     'dove': 'Biblioteca del Lycaeum'},
]

# --- la Cronologia di Britannia (onda 4) ------------------------------------------------------------------------------
# Le ere nell'ordine della storia. Le voci si riconoscono come le canzoni: 'inizio' e 'fine' stanno nelle battute del
# personaggio. Le note dicono che cosa lega quelle parole agli altri giochi: brevi, mai mescolate al testo del gioco, e
# coperte dallo spoiler (api_biblioteca.php). Dove l'originale si prende una licenza (Zeke, che combatte' una guerra
# finita da piu' di cent'anni) la nota lo dice, senza correggerlo.
# Fonti delle note, lette il 23/12/2026 (niente a memoria):
#   Ultima I-VI: en.wikipedia.org, le voci dei sei giochi (anni, sottotitoli, trama; Sosaria che diventa Britannia: la
#     voce di Ultima IV; Ultima II sulla Terra e poi ricondotto a Sosaria: la voce di Ultima II)
#   Mondain, Minax, Exodus, i Signori delle Ombre, Blackthorn, Zeke, la cronologia: wiki.ultimacodex.com, le voci omonime
#     e Timeline_of_the_Ultima_universe (Ultima V 137-139, Ultima VI 161-163)
#   Knights of Legend, Tangled Tales, Windwalker: en.wikipedia.org; Caverns of Freitag e Dr. Cat: wiki.ultimacodex.com
#     (Easter_egg, Gertan, Dr._Cat_(David_Shapiro))
ERE = [
    {'id': 'prima', 'titolo': 'La Prima Era delle Tenebre', 'testi': [62],
     'nota': {'gioco': 'Ultima I', 'anno': 1981, 'testo': 'Mondain non si poteva uccidere, finché durava la sua Gemma '
              'dell\'Immortalità: bisognava tornare indietro nel tempo e distruggerla prima che fosse compiuta.'},
     'voci': [
         {'id': 'statua_mondain', 'npc': 189, 'nome': 'La statua di Mondain', 'luogo': 'nelle catacombe',
          'inizio': 'ricordate come fosse ieri la vostra vittoria su mondain', 'fine': 'per frantumare la sua gemma del potere',
          'nota': {'gioco': 'Ultima I', 'anno': 1981, 'testo': 'Le quattro pietre sono le gemme che muovevano la macchina del tempo.'}},
         {'id': 'zeke_battaglia', 'npc': 150, 'luogo': 'vicino a Yew',
          'inizio': 'fu una brutta faccenda ma mondain andava fermato', 'fine': 'fu una brutta faccenda ma mondain andava fermato',
          'nota': {'gioco': 'Ultima VI', 'anno': 1990, 'testo': 'Nella cronologia della saga Mondain cadde ben più di un '
                   'secolo prima: Zeke ne parla come di cosa sua, e il gioco non spiega altro.'}},
         {'id': 'zeke_eta', 'npc': 150, 'luogo': 'vicino a Yew',
          'inizio': 'si vede che non siete di queste parti', 'fine': 'finche l avatar e vivo'},
         {'id': 'gideon_sgherri', 'npc': 83, 'luogo': 'a Skara Brae',
          'inizio': 'quando gli sgherri di mondain uccisero sua moglie', 'fine': 'quando gli sgherri di mondain uccisero sua moglie'},
         {'id': 'yorl_tempesta', 'npc': 86, 'luogo': 'a Skara Brae',
          'inizio': 'io dico che fu opera di mondain', 'fine': 'fu allora che persi mio padre'},
         {'id': 'yorl_scagnozzo', 'npc': 86, 'luogo': 'a Skara Brae',
          'inizio': 'un tempo era uno degli scagnozzi di mondain', 'fine': 'gli girerei al largo'},
         {'id': 'ephemerides_sosaria', 'npc': 35, 'luogo': 'a Moonglow',
          'inizio': 'le maree di britannia dipendono dall azione delle due lune', 'fine': 'sul nostro mondo sosaria',
          'nota': {'gioco': 'Ultima IV', 'anno': 1985, 'testo': 'Sosaria era il nome del mondo nei primi giochi: diventò '
                   'Britannia dopo la caduta della Triade del Male.'}},
     ]},
    {'id': 'seconda', 'titolo': 'La Seconda Era delle Tenebre', 'testi': [63],
     'nota': {'gioco': 'Ultima II', 'anno': 1982, 'testo': 'Quella caccia a Minax si svolgeva sulla Terra, attraverso porte '
              'aperte nel tempo: solo i giochi successivi la raccontarono come una storia di Sosaria.'},
     'voci': [
         {'id': 'statua_minax', 'npc': 190, 'nome': 'La statua di Minax', 'luogo': 'nelle catacombe',
          'inizio': 'ricordate molto bene la vostra vittoria su minax', 'fine': 'distruggeste le sue opere malvagie'},
     ]},
    {'id': 'terza', 'titolo': 'La Terza Era delle Tenebre', 'testi': [64],
     'nota': {'gioco': 'Ultima III: Exodus', 'anno': 1983, 'testo': 'Exodus, figlio di Mondain e Minax, era in parte creatura e '
              'in parte macchina: lo si fermava con quattro carte, inserite nell\'ordine giusto.'},
     'voci': [
         {'id': 'statua_exodus', 'npc': 191, 'nome': 'La statua di Exodus', 'luogo': 'nelle catacombe',
          'inizio': 'ricordate ancora vividamente la vostra vittoria su exodus', 'fine': 'inducendola a distruggere se stessa'},
     ]},
    {'id': 'ricerca', 'titolo': 'La Ricerca dell\'Avatar', 'testi': [65],
     'nota': {'gioco': 'Ultima IV: Quest of the Avatar', 'anno': 1985, 'testo': 'Non c\'era un nemico da abbattere: si diventava '
              'Avatar praticando le otto virtù, e il Codex attendeva in fondo al Grande Abisso Stigio.'},
     'voci': [
         {'id': 'terri_madre', 'npc': 30, 'luogo': 'a Britain',
          'inizio': 'mia madre mi raccontava storie su di voi quando ero bambina', 'fine': 'subito dopo che recuperaste il codex'},
         {'id': 'lord_british_sguardo', 'npc': 5, 'luogo': 'nel suo castello',
          'inizio': 'ho visto quello sguardo una volta sola', 'fine': 'ovunque vi porti la vostra missione'},
     ]},
    {'id': 'guerrieri', 'titolo': 'Guerrieri del Destino', 'testi': [66],
     'nota': {'gioco': 'Ultima V: Warriors of Destiny', 'anno': 1988, 'testo': 'I tre Signori delle Ombre erano nati dai '
              'frammenti della Gemma di Mondain. Blackthorn, sconfitto, scelse l\'esilio al processo.'},
     'voci': [
         {'id': 'finn_travestito', 'npc': 163, 'luogo': 'a Britain',
          'inizio': 'anche lui e travestito sapete', 'fine': 'in realta e blackthorn'},
         {'id': 'finn_giullare', 'npc': 163, 'luogo': 'a Britain',
          'inizio': 'ho deciso che l esilio era una pena troppo dura per lui', 'fine': 'prendere in giro il mio naso',
          'nota': {'gioco': 'Ultima V', 'anno': 1988, 'testo': 'L\'esilio di Blackthorn c\'era stato davvero: lo portò via una '
                   'porta lunare rossa. Il resto lo racconta Finn.'}},
     ]},
    {'id': 'falso_profeta', 'titolo': 'Il Falso Profeta', 'testi': [112],
     'nota': {'gioco': 'Ultima VI: The False Prophet', 'anno': 1990, 'testo': 'Questa storia la state scrivendo voi. Nella saga '
              'comincia poco più di vent\'anni dopo il ritorno di Lord British.'},
     'voci': [
         {'id': 'taynith_abisso', 'npc': 136, 'luogo': 'con gli zingari',
          'inizio': 'abisso montagne e gorgo', 'fine': 'non riesco a capire che cosa significhi'},
     ]},
    {'id': 'altri_mondi', 'titolo': 'Voci da altri mondi', 'testi': [61, 68, 60, 67],
     'note_testi': {
         '61': {'gioco': 'Knights of Legend', 'anno': 1989, 'testo': 'Un altro gioco di Origin, la casa di Ultima: liberare '
                'Seggallion era la grande impresa.'},
         '68': {'gioco': 'Caverns of Freitag', 'anno': 1982, 'testo': 'Il gioco di David Shapiro, che poi lavorò a Ultima VI e '
                'ci si ritrovò dentro: il suo alter ego è Dr. Cat, il taverniere di Paws.'},
         '60': {'gioco': 'Tangled Tales', 'anno': 1989, 'testo': 'Un altro gioco di Origin, sulle disavventure di un '
                'apprendista mago.'},
         '67': {'gioco': 'Windwalker', 'anno': 1989, 'testo': 'Un altro gioco di Origin, il seguito di Moebius.'},
     },
     'voci': [
         {'id': 'seggallion_terra', 'npc': 162, 'luogo': 'a Serpent\'s Hold',
          'inizio': 'una terra a voi sconosciuta ne sono certo', 'fine': 'sconosciuta quanto la vostra lo e per me'},
         {'id': 'seggallion_pildar', 'npc': 162, 'luogo': 'a Serpent\'s Hold',
          'inizio': 'non e molto diverso dal vostro mondain', 'fine': 'non e molto diverso dal vostro mondain',
          'nota': {'gioco': 'Knights of Legend', 'anno': 1989, 'testo': 'Parla di Pildar, il signore oscuro che nel suo gioco lo '
                   'teneva prigioniero.'}},
         {'id': 'gertan_freitag', 'npc': 124, 'luogo': 'a Cove',
          'inizio': 'allora avete sentito della volta che uccisi il grande drago freitag', 'fine': 'e passato tanto tempo',
          'nota': {'gioco': 'Caverns of Freitag', 'anno': 1982, 'testo': 'La bestia che si affrontava in quel gioco. Il nome '
                   'veniva da un drago di pezza dell\'autore.'}},
     ]},
]
MAX_NOTA = 220    # caratteri al piu' di una nota


def piano(s):
    s = unicodedata.normalize('NFD', s.lower())
    return ''.join(c for c in s if not unicodedata.combining(c))


def parole(s):
    return ' ' + ' '.join(re.sub(r'[^a-z0-9]+', ' ', piano(s)).split()) + ' '


def leggi(nome):
    with open(os.path.join(DATI, nome), encoding='utf-8') as f:
        return json.load(f)


def titolo_di(testo):
    """Il titolo di un testo: la traduzione della prima scritta gargoyle, se no la prima riga (senza < >)."""
    m = re.match(r'\s*<([^>]*)>\s*&([^&]*)&', testo)
    if m:
        return m.group(2).strip()
    riga = next((r.strip() for r in testo.split('\n') if r.strip()), '')
    riga = re.sub(r'[<>&]', '', riga).strip()
    if len(riga) > 70:
        riga = riga[:68].rsplit(' ', 1)[0] + '…'
    return riga


def runico(testo):
    """Vero se il titolo e' tutto in una scritta del gioco (<...> senza traduzione): si mostra in rune."""
    return bool(re.match(r'\s*<[^>]*>\s*($|\n)', testo)) and '&' not in testo.split('\n')[0]


def parole_scritte(libri):
    """Le coppie scritta gargoyle (minuscole fra < >) e traduzione (&...&) dei testi: [{testo, gargoyle, traduzione}]."""
    r = []
    for k, t in sorted(libri.items(), key=lambda x: int(x[0])):
        for m in re.finditer(r'<([^>]*)>\s*&([^&]*)&', t):
            g, tr = m.group(1).strip(), ' '.join(m.group(2).split())
            if g and g == g.lower() and tr and len(g.split()) <= PAROLE_GLOSSARIO and not tr.startswith('('):
                r.append({'testo': int(k), 'gargoyle': g, 'traduzione': tr})
    return r


def luoghi_e_ingressi():
    luoghi = [l for l in leggi('luoghi.json') if all(k in l for k in ('nome', 'en', 'x', 'y', 'z'))]
    ingressi = leggi('ingressi.json').get('ingressi', [])
    return luoghi, ingressi


def zona(x, y, z, luoghi, ingressi):
    n, x0, y0, x1, y1 = CASTELLO
    if z == 0 and x0 <= x <= x1 and y0 <= y <= y1:
        return n
    for nome, (za, zb), rx0, ry0, rx1, ry1 in RIQUADRI:
        if za <= z <= zb and rx0 <= x <= rx1 and ry0 <= y <= ry1:
            return nome
    if 1 <= z <= 4:
        meglio, dist = None, math.inf
        for i in ingressi:
            for p in i.get('passaggi', []):
                d = math.hypot(p['ax'] - x, p['ay'] - y)
                if p.get('az') == z and d <= RAGGIO_INGRESSO and d < dist:
                    meglio, dist = i['nome'], d
        return meglio or SOTTO
    for limite in (1, LONTANO):
        meglio, dist = None, math.inf
        for l in luoghi:
            if l['z'] != z:
                continue
            d = math.hypot(l['x'] - x, l['y'] - y) / (80 if l['en'] in CITTA else 20)
            if d <= limite and d < dist:
                meglio, dist = l['nome'], d
        if meglio:
            return meglio
    return GARGOYLE if z == 5 else None


def posti_dei_testi():
    """{numero del testo: [(nome dell'oggetto, x, y, z, numero dell'oggetto)]} dal mondo del gioco."""
    posti = {}

    def visita(o, x, y, z):
        if 'libro' in o:
            posti.setdefault(int(o['libro']), []).append((o['n'], x, y, z, o['o']))
        for d in o.get('dentro') or []:
            visita(d, x, y, z)
    for z in range(6):
        for o in leggi('oggetti_%d.json' % z):
            visita(o, o['x'], o['y'], z)
    return posti


def oggetti_dei_testi():
    """{numero del testo: i numeri degli oggetti che lo portano} (la k1 del cubo 'letture')."""
    return {k: sorted({x[4] for x in p}) for k, p in posti_dei_testi().items()}


def testi(libri):
    luoghi, ingressi = luoghi_e_ingressi()
    posti = posti_dei_testi()
    r = {}
    for k, t in libri.items():
        n = int(k)
        p = posti.get(n, [])
        tipo = TIPO_DI.get(p[0][0]) if p else FUORI_DAL_MONDO.get(n)
        if tipo is None:
            sys.exit('genera_biblioteca.py: tipo sconosciuto per il testo %s (%s)' % (k, p[:1]))
        v = {'tipo': tipo, 'titolo': TITOLI.get(n) or titolo_di(t)}
        if runico(t):
            v['runico'] = 1
        if n in IN_CIMA:
            v['in_cima'] = 1
        if p:
            luogo = zona(p[0][1], p[0][2], p[0][3], luoghi, ingressi)
            if luogo:
                v['luogo'] = luogo
            v['z'] = p[0][3]
            if len(p) > 1:
                v['copie'] = len(p)
        else:
            v['dono'] = 1
        r[k] = v
    return r


# --- i controlli --------------------------------------------------------------------------------------------------
def battute():
    """npc -> le battute italiane del suo copione (dialoghi.po, contesto = 'dialogo' di album.json), piane e in parole."""
    import u6po
    po = u6po.read(DIALOGHI)
    per_copione = {}
    for (ctx, en), e in po.items():
        if ctx.endswith('|tabella'):      # le frasi scelte a caso (DPRINT), per esempio le tessere di Taynith
            ctx = ctx.split('|')[0]
        if '|' in ctx:
            continue
        s = re.sub(r'\$[A-Z0-9]', ' ', (e.msgstr or en)).replace('@', '')
        per_copione.setdefault(ctx, []).append(s)
    album = {a['id']: a.get('dialogo') for a in leggi('album.json') if isinstance(a, dict) and 'id' in a}
    return {npc: per_copione.get(c, []) for npc, c in album.items() if c}


def trova(fonte, righe):
    """Vero se la fonte riconosce una delle righe (le battute del copione: nel gioco una riga puo' riunirne due, e una
    battuta puo' andare su piu' righe; qui basta che stia in una battuta)."""
    for r in righe:
        if 'regex' in fonte and re.search(fonte['regex'], piano(r)):
            return True
        if 'cerca' in fonte and parole(fonte['cerca']) in parole(r):
            return True
    return False


def controlla(dati):
    problemi = []
    per_npc = battute()
    libri = leggi('libri.json')

    def fonti_di(voce, chi):
        for f in voce.get('fonti', []):
            if not trova(f, per_npc.get(f['npc'], [])):
                problemi.append('%s %s: la frase %r non e\' nel copione del personaggio %d' % (chi, voce['id'],
                                f.get('cerca') or f.get('regex'), f['npc']))
        for k in voce.get('libri', []):
            if str(k) not in libri:
                problemi.append('%s %s: il testo %s non c\'e\' in libri.json' % (chi, voce['id'], k))
    for v in dati['taccuino']['mantra']:
        fonti_di(v, 'mantra')
        testi_voce = [libri[str(k)] for k in v.get('libri', [])]
        if v.get('libri') and not any(parole(v['mantra']) in parole(t) for t in testi_voce):
            problemi.append('mantra %s: %r non e\' nei suoi libri' % (v['id'], v['mantra']))
    for chiave in ('sillabe', 'parole', 'burle'):
        for v in dati['taccuino'][chiave]:
            if 'fonti' in v or 'libri' in v:
                fonti_di(v, chiave)
    for c in dati['canzoni']:
        righe = per_npc.get(c['npc'], [])
        for campo in ('inizio', 'fine'):
            if campo in c and not trova({'cerca': c[campo]}, righe):
                problemi.append('canzone %s: %s %r non e\' nel copione del personaggio %d' % (c['id'], campo, c[campo], c['npc']))
    controlla_collezioni(dati, problemi)
    controlla_cronologia(per_npc, libri, problemi)
    ids = [v['id'] for k in ('mantra', 'sillabe', 'parole', 'burle') for v in dati['taccuino'][k]] + [c['id'] for c in dati['canzoni']]
    ids += [v['id'] for e in ERE for v in e['voci']]
    doppi = sorted({i for i in ids if ids.count(i) > 1})
    if doppi:
        problemi.append('voci con lo stesso id: %s' % ', '.join(doppi))
    if len(dati['testi']) != len(libri):
        problemi.append('testi: %d invece di %d' % (len(dati['testi']), len(libri)))
    icone = leggi('../assets/u6/icone.json').get('tessere', {})
    for t in dati['tipi']:
        if str(t['tessera']) not in icone:
            problemi.append('tipo %s: la tessera %d non e\' nel foglio ridotto' % (t['id'], t['tessera']))
    return problemi


def controlla_collezioni(dati, problemi):
    """Ogni collezione ha testi del tipo e del luogo che dice, e il suo traguardo in catalogo.json chiede proprio quelli."""
    icone = leggi('../assets/u6/icone.json').get('tessere', {})
    tessere = leggi('sprite.json')['tessera']      # la tessera di ogni oggetto, come sulla Mappa
    traguardi = {t['id']: t for t in leggi('catalogo.json')['traguardi']}
    oggetti = oggetti_dei_testi()
    for c in dati['collezioni']:
        chi = 'collezione %s' % c['id']
        voci = [dati['testi'].get(str(k)) for k in c['testi']]
        if None in voci or len(set(c['testi'])) != len(c['testi']):
            problemi.append('%s: un testo che non c\'e\', o due volte lo stesso' % chi)
            continue
        if len({v['tipo'] for v in voci}) != 1:
            problemi.append('%s: testi di tipi diversi' % chi)
        if c.get('dove') and [v for v in voci if v.get('luogo') != c['dove']]:
            problemi.append('%s: un testo non sta in «%s»' % (chi, c['dove']))
        if c.get('dove') == 'Biblioteca del Lycaeum':
            tutti = sorted(int(k) for k, v in dati['testi'].items() if v.get('luogo') == c['dove'] and v['tipo'] == 'libro')
            if tutti != sorted(c['testi']):
                problemi.append('%s: i libri del Lycaeum sono %s' % (chi, tutti))
        basi = {tessere.get(str(o)) for k in c['testi'] for o in oggetti[k]}
        if c['tessera'] not in basi:
            problemi.append('%s: la tessera %d non e\' quella dei suoi oggetti (%s)' % (chi, c['tessera'], sorted(basi)))
        if str(c['tessera']) not in icone:
            problemi.append('%s: la tessera %d non e\' nel foglio ridotto' % (chi, c['tessera']))
        cond = traguardi.get(c['traguardo'], {}).get('condizione')
        attesa = {'tipo': 'conteggio', 'metrica': 'letture', 'k1': sorted({o for k in c['testi'] for o in oggetti[k]}),
                  'k2': c['testi'], 'distinte': True, 'min': len(c['testi'])}
        if cond != attesa:
            problemi.append('%s: il traguardo «%s» di catalogo.json deve chiedere %s' % (chi, c['traguardo'], json.dumps(attesa)))


def controlla_cronologia(per_npc, libri, problemi):
    for e in ERE:
        for k in e['testi']:
            if str(k) not in libri:
                problemi.append('era %s: il testo %s non c\'e\' in libri.json' % (e['id'], k))
        for v in e['voci']:
            for campo in ('inizio', 'fine'):
                if not trova({'cerca': v[campo]}, per_npc.get(v['npc'], [])):
                    problemi.append('voce %s: %s %r non e\' nel copione del personaggio %d' % (v['id'], campo, v[campo], v['npc']))
        note = [e.get('nota')] + [v.get('nota') for v in e['voci']] + list(e.get('note_testi', {}).values())
        for n in filter(None, note):
            if set(n) != {'gioco', 'anno', 'testo'} or not 1981 <= n['anno'] <= 1990 or len(n['testo']) > MAX_NOTA:
                problemi.append('era %s: nota senza gioco, anno o testo, o piu\' lunga di %d: %s' % (e['id'], MAX_NOTA, n))
        if set(e.get('note_testi', {})) - {str(k) for k in e['testi']}:
            problemi.append('era %s: una nota su un testo che non e\' suo' % e['id'])


def cronologia():
    return {'_nota': 'Generato da mappa/strumenti/genera_biblioteca.py (che spiega i campi e dice le fonti delle note): non '
                     'modificare a mano. Lo legge solo inc/api_biblioteca.php, che applica lo spoiler.', 'ere': ERE}


def componi():
    libri = leggi('libri.json')
    nomi = leggi('nomi_oggetti.json') if os.path.isfile(os.path.join(DATI, 'nomi_oggetti.json')) else {}
    strumenti = []
    for s in STRUMENTI:
        nome = nomi.get(str(s['obj'])) if isinstance(nomi, dict) else None
        nome = nome[0] if isinstance(nome, list) and nome else nome
        strumenti.append({'obj': s['obj'], 'nome': nome if isinstance(nome, str) else None, 'tessera': s['tessera']})
    return {
        '_nota': 'Generato da mappa/strumenti/genera_biblioteca.py (che spiega i campi): non modificare a mano.',
        'tipi': TIPI,
        'testi': testi(libri),
        'taccuino': {'mantra': MANTRA, 'sillabe': SILLABE, 'singolarita': SINGOLARITA,
                     'parole': PAROLE_DETTE, 'parole_scritte': parole_scritte(libri), 'burle': BURLE},
        'canzoni': CANZONI,
        'pietre': PIETRE,
        'strumenti': strumenti,
        'collezioni': COLLEZIONI,
    }


def main():
    solo_controllo = '--controlla' in sys.argv[1:]
    dati = componi()
    problemi = controlla(dati)
    for p in problemi:
        print('genera_biblioteca.py:', p, file=sys.stderr)
    if problemi:
        sys.exit(1)
    if solo_controllo:
        print('biblioteca: %d testi, %d voci del taccuino, %d canzoni, %d collezioni, %d ere con %d voci: tutto torna' % (
              len(dati['testi']), sum(len(v) for v in dati['taccuino'].values() if isinstance(v, list)), len(dati['canzoni']),
              len(dati['collezioni']), len(ERE), sum(len(e['voci']) for e in ERE)))
        return
    for nome, d in (('biblioteca.json', dati), ('cronologia.json', cronologia())):
        out = os.path.join(DATI, nome)
        with open(out + '.tmp', 'w', encoding='utf-8') as f:
            f.write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')
        os.replace(out + '.tmp', out)
        print('scritto %s' % os.path.relpath(out))


if __name__ == '__main__':
    main()
