#!/usr/bin/env python3
"""F6.6, verificatore: i popup dello strato «Botteghe» della Mappa (banco di cv.py acceso).

    python3 popup.py 'index.php?ora=10#0/6/379/406' 'Anya ' 'Dr Cat' ... [--foto FILE] [--w W --h H --tel]

Accende lo strato (se spento), elenca i segni (titolo, chiusa, posizione) e apre il popup di ogni prefisso dato.
"""
import asyncio
import json
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import cv  # noqa: E402
import banco_pagine as bp  # noqa: E402
import websockets  # noqa: E402

ACCENDI = r"""(function(){var c=document.querySelector('#strati input[data-strato="botteghe"]'); if(!c) return null;
 if(!c.checked){c.checked=true;c.dispatchEvent(new Event('change',{bubbles:true}));} return true;})()"""
SEGNI = r"""[].map.call(document.querySelectorAll('.segno-bottega, .segno-bottega-pallino'),function(x){var r=x.getBoundingClientRect();
 return [x.title, x.classList.contains('chiusa'), Math.round(r.left), Math.round(r.top)];})"""
POPUP = r"""(function(){var m=[].filter.call(document.querySelectorAll('.segno-bottega, .segno-bottega-pallino'),function(x){return x.title.indexOf(%s)===0;});
 if(!m.length) return {errore:'nessun segno', prefisso:%s}; var out=[];
 return new Promise(function(r){ var i=0; (function giro(){ if(i>=m.length){r(out);return;} var x=m[i++]; x.click();
   setTimeout(function(){var p=document.querySelector('.leaflet-popup-content'); out.push({titolo:x.title, chiusa:x.classList.contains('chiusa'),
   popup:p?p.innerText.replace(/\s+/g,' '):null, html:p?p.innerHTML:null}); var c=document.querySelector('.leaflet-popup-close-button'); if(c) c.click(); setTimeout(giro,200);},500);})();});})()"""


async def principale(url, prefissi, foto=None, w=1280, h=900, tel=False):
    async with websockets.connect(cv.ws_pagina(), max_size=2 ** 27) as ws:
        pg = bp.Pagina(ws)
        await pg.avvia()
        await pg.misura(w, h, tel, 3 if tel else 1)
        await pg.vai('http://127.0.0.1:%d/%s' % (cv.PORTA, url))
        await pg.aspetta(ACCENDI, 25)
        await asyncio.sleep(2.5)
        segni = await pg.valuta(SEGNI)
        out = {'segni': len(segni), 'popup': {}}
        if foto:
            await pg.scatta(foto)
        for p in prefissi:
            out['popup'][p] = await pg.valuta(POPUP % (json.dumps(p), json.dumps(p)))
        out['console'] = pg.errori
        out['larghezza'] = await pg.valuta('[document.documentElement.scrollWidth, innerWidth]')
        pg.compito.cancel()
        return out, segni


def main():
    a = sys.argv[1:]
    def opz(n, d=None):
        return a[a.index(n) + 1] if n in a else d
    salta = set()
    for n in ('--foto', '--w', '--h'):
        if n in a:
            salta |= {a.index(n), a.index(n) + 1}
    pref = [x for i, x in enumerate(a[1:], 1) if i not in salta and not x.startswith('--')]
    out, segni = asyncio.run(principale(a[0], pref, opz('--foto'), int(opz('--w', 1280)), int(opz('--h', 900)), '--tel' in a))
    if '--segni' in a:
        out['elenco'] = segni
    for p, v in out['popup'].items():
        for x in (v if isinstance(v, list) else [v]):
            if isinstance(x, dict):
                x.pop('html', None) if '--html' not in a else None
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
