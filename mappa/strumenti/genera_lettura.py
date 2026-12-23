#!/usr/bin/env python3
"""Carattere di lettura del sito (famiglia CSS «U6 Lettura»), per ogni testo che superi due righe.

  URWBookman-Light.otf        -> web/assets/u6/font/lettura.woff2
  URWBookman-LightItalic.otf  -> web/assets/u6/font/lettura-corsivo.woff2
  URWBookman-Demi.otf         -> web/assets/u6/font/lettura-nero.woff2
  URWBookman-DemiItalic.otf   -> web/assets/u6/font/lettura-nero-corsivo.woff2

URW Bookman viene dal pacchetto fonts-urw-base35 (/usr/share/fonts/opentype/urw-base35/). Lo
strumento non tocca i contorni: tiene solo i caratteri che servono all'italiano, con la
crenatura (kern) e le legature ff fi fl ffi ffl (liga: l'altra legatura di Bookman, N r . -> №,
cambierebbe il testo e si toglie), e salva in WOFF2 (circa 15 KB per stile).
Caratteri: ASCII stampabile, à è é ì ò ù À È É Ì Ò Ù, « » ‘ ’ “ ” – — … · ° €, ª º ×, spazio non
separabile e trattino facoltativo, piu' ogni carattere che compare nei testi del sito (le
stringhe di web/dati/*.json e il testo dei *.php) e che Bookman possiede; quelli che Bookman non
ha sono segnalati.
Licenza: AGPL-3 (/usr/share/doc/fonts-urw-base35/copyright; l'eccezione per i font vale solo
dentro file PostScript o PDF); lo strumento la copia accanto ai font come LICENZA-URW-Bookman.txt,
con l'avviso delle modifiche datato MODIFICA.
Uscita deterministica: rigenerando si ottengono gli stessi byte.

Uso: python3 genera_lettura.py
"""
import glob
import json
import os

from fontTools import subset

QUI = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(QUI, '..', 'web')
USCITA = os.path.join(WEB, 'assets', 'u6', 'font')
ORIGINE = '/usr/share/fonts/opentype/urw-base35'
COPYRIGHT = '/usr/share/doc/fonts-urw-base35/copyright'
SORGENTE = 'https://github.com/ArtifexSoftware/urw-base35-fonts'
STILI = (('URWBookman-Light.otf', 'lettura.woff2'),
         ('URWBookman-LightItalic.otf', 'lettura-corsivo.woff2'),
         ('URWBookman-Demi.otf', 'lettura-nero.woff2'),
         ('URWBookman-DemiItalic.otf', 'lettura-nero-corsivo.woff2'))
MODIFICA = '24/09/2026'           # data dell'avviso di modifica (AGPL-3 §5a): fissa, per l'uscita
                                  # ripetibile; va aggiornata quando cambia la ricetta qui sotto
ITALIANO = ('àèéìòùÀÈÉÌÒÙ'
            '«»‘’“”–—…·°€'
            'ªº×'
            '\u00a0\u00ad')          # spazio non separabile, trattino facoltativo


def stringhe(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for k, v in o.items():
            yield k
            yield from stringhe(v)
    elif isinstance(o, list):
        for v in o:
            yield from stringhe(v)


def caratteri_dei_testi():
    """I caratteri non ASCII delle stringhe di web/dati/*.json e del testo dei *.php del sito."""
    visti = set()
    for percorso in sorted(glob.glob(os.path.join(WEB, 'dati', '*.json'))):
        with open(percorso, encoding='utf-8') as f:
            for s in stringhe(json.load(f)):
                visti.update(c for c in s if ord(c) > 0x7e)
    for percorso in sorted(glob.glob(os.path.join(WEB, '**', '*.php'), recursive=True)):
        with open(percorso, encoding='utf-8') as f:
            visti.update(c for c in f.read() if ord(c) > 0x7e)
    return visti


def solo_legature_f(font):
    """Delle legature di Bookman restano ff fi fl ffi ffl: le altre cambierebbero il testo
    (N r . diventa il segno di numero №). Fatto prima del sottoinsieme, cosi' i glifi che
    servivano solo a quelle legature non entrano nel font."""
    for lookup in font['GSUB'].table.LookupList.Lookup:
        if lookup.LookupType == 4:
            for st in lookup.SubTable:
                st.ligatures = {primo: v for primo, v in st.ligatures.items() if primo == 'f'}


def licenza():
    """Il paragrafo dei font e il testo dell'AGPL-3 dal file copyright di Debian."""
    righe = open(COPYRIGHT, encoding='utf-8').read().split('\n')

    def paragrafo(inizio):
        i = righe.index(inizio)
        corpo = [righe[i].split(': ', 1)[1]]
        for r in righe[i + 1:]:
            if not r.startswith(' '):
                break
            corpo.append('' if r == ' .' else r[1:])
        return i, corpo

    i, eccezione = paragrafo('License: AGPL-3 with Font exception')
    j = i
    while righe[j - 1].strip():          # risale a «Files: *» e «Copyright:» dello stesso paragrafo
        j -= 1
    campi = righe[j:i]
    _, agpl = paragrafo('License: AGPL-3')
    testa = [
        'I file lettura*.woff2 di questa cartella sono sottoinsiemi di URW Bookman (URW Base 35,',
        '(URW)++ Design & Development, URW Software), presi dal pacchetto Debian fonts-urw-base35',
        '(%s/URWBookman-*.otf).' % ORIGINE,
        'Modifiche del %s: solo la scelta dei caratteri, le legature ridotte a ff fi fl ffi ffl,' % MODIFICA,
        'la tabella CFF riscritta senza subroutine e la conversione in WOFF2, fatte con fontTools da',
        'mappa/strumenti/genera_lettura.py (progetto della mod italiana di Ultima VI); i disegni dei',
        'glifi sono quelli originali. La fonte corrispondente sono i font originali e quello strumento.',
        'Sorgente dei font: %s' % SORGENTE,
        '',
        'Sul sito questi file valgono sotto la AGPL-3: l\'eccezione riportata qui sotto riguarda',
        'solo l\'inclusione dei font in un file PostScript o PDF.',
        '',
        'Dal file %s:' % COPYRIGHT,
        '',
    ]
    return '\n'.join(testa + campi + ['License: ' + eccezione[0]] + eccezione[1:] +
                     ['', '', 'Testo della licenza AGPL-3:', ''] + agpl[1:]).rstrip() + '\n'


def main():
    os.makedirs(USCITA, exist_ok=True)
    richiesti = set(range(0x20, 0x7f)) | {ord(c) for c in ITALIANO}
    dai_testi = {ord(c) for c in caratteri_dei_testi()}
    presi, assenti = set(), set()        # su tutti e quattro gli stili
    for sorgente, file in STILI:
        opz = subset.Options()
        opz.flavor = 'woff2'
        opz.layout_features = ['kern', 'liga']
        opz.desubroutinize = True        # WOFF2 comprime meglio i contorni senza subroutine
        font = subset.load_font(os.path.join(ORIGINE, sorgente), opz)
        solo_legature_f(font)
        cmap = font.getBestCmap()
        mancano = sorted(richiesti - set(cmap))
        assert not mancano, '%s: mancano %s' % (sorgente, ' '.join('U+%04X' % c for c in mancano))
        extra = sorted(c for c in dai_testi - richiesti if c in cmap)
        presi.update(extra)
        assenti.update(c for c in dai_testi - richiesti if c not in cmap)
        s = subset.Subsetter(opz)
        s.populate(unicodes=sorted(richiesti) + extra)
        s.subset(font)
        subset.save_font(font, os.path.join(USCITA, file), opz)
        print('%-28s -> %-26s %5d byte, %d caratteri' % (sorgente, file, os.path.getsize(os.path.join(USCITA, file)),
                                                         len(font.getBestCmap())))
    print('dai testi del sito, oltre alla lista:', ' '.join(chr(c) for c in sorted(presi)) or 'niente')
    if assenti:
        print('ATTENZIONE, nei testi ma non in Bookman (in almeno uno stile):',
              ' '.join('U+%04X' % c for c in sorted(assenti)))
    with open(os.path.join(USCITA, 'LICENZA-URW-Bookman.txt'), 'w', encoding='utf-8') as f:
        f.write(licenza())
    print('scritto LICENZA-URW-Bookman.txt')


if __name__ == '__main__':
    main()
