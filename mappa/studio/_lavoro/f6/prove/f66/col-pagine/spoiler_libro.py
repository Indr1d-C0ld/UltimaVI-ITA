#!/usr/bin/env python3
"""F6.6, verificatore: lo spoiler del libro «Botteghe» ai tre livelli, cercando nel DOM intero (testo e attributi, indice
compreso) cio' che il livello non deve lasciar vedere (botteghe.md:504-518; D38 a). Usa il banco di cv.py gia' acceso
(stato e partita li sceglie chi lo lancia).

    python3 spoiler_libro.py [livelli: 0,1,2] [--cerca PAROLA]

Per ogni livello: i nomi dei bottegai non incontrati (livello 0), i nomi delle voci di spoiler >= 1 (livello 0) e >= 2
(livello 1), i prezzi e le note delle voci di livello 1 (livello 1), le parole proibite del giro e dei difetti, e le
parole della lista PROIBITE sotto (con la loro ragione).
"""
import asyncio
import json
import os
import re
import sys
import urllib.request

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import cv  # noqa: E402

WEB = '/data/claude/ultima6/mappa/web'
DOM_JS = r"""(function(){var t=document.getElementById('testo-manuale'), i=document.getElementById('voci-indice');
 if(!t||!document.querySelector('.testata-botteghe')) return null;
 var att=[]; [t,i].forEach(function(r){ if(!r) return; r.querySelectorAll('*').forEach(function(e){ for(var k=0;k<e.attributes.length;k++){var a=e.attributes[k]; if(!/^(class|style|id|href|scope|width|height|src|alt|role|aria-hidden|data-tessera|data-colonna|data-unitario)$/.test(a.name)) att.push(a.name+'='+a.value);} }); });
 return {testo: t.innerText + '\n' + (i? i.innerText:''), attributi: att};})()"""


def main():
    livelli = [int(x) for x in (sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '0,1,2').split(',')]
    cerca = sys.argv[sys.argv.index('--cerca') + 1] if '--cerca' in sys.argv else ''
    dati = json.load(open(os.path.join(WEB, 'dati', 'botteghe.json'), encoding='utf-8'))
    ctx = json.load(urllib.request.urlopen('http://127.0.0.1:%d/api.php?azione=personaggi' % cv.PORTA))
    noti = {1, 2, 3, 4, 202} | set(ctx.get('conosciuti') or []) | set(ctx.get('compagni') or []) | set(ctx.get('meditati') or [])
    for n, x in enumerate(ctx.get('flag') or []):
        if x & 1:
            noti.add(n)
    fatti = {'%s/%s' % (p['quest'], p['passo']) for p in ctx.get('passi') or []}
    esito = 0
    for l in livelli:
        cv.banco().imposta_spoiler(l)
        url = 'manuale.php#n15'
        if cerca:
            url = 'manuale.php#n15'
        js = DOM_JS
        if cerca:
            js = ("(function(){var c=document.getElementById('cerca-manuale');c.value=%s;c.dispatchEvent(new Event('input'));"
                  "return new Promise(function(r){setTimeout(function(){r(%s);},700);});})()" % (json.dumps(cerca), DOM_JS))
        r = asyncio.run(cv.vai(url, attendi="document.querySelector('.testata-botteghe')", js=js, pausa=1.2))
        d = r.get('js') or {}
        testo = d.get('testo', '')
        att = '\n'.join(d.get('attributi', []))
        tutto = testo + '\n' + att
        problemi = []
        for b in dati['botteghe']:
            sb = b.get('spoiler') or 0
            conosciuto = b['png'] in noti
            if l == 0 and not conosciuto and re.search(r'\b%s\b' % re.escape(b['nome']), tutto):
                # il nome puo' comparire per altre ragioni: si mostra il contesto
                m = re.search(r'.{0,60}\b%s\b.{0,60}' % re.escape(b['nome']), tutto)
                problemi.append('livello 0: il nome del non incontrato %s (%d) compare: «%s»' % (b['nome'], b['png'], m.group(0).replace('\n', ' ')))
            if l < 2 and sb >= 2 and re.search(r'\b%s\b' % re.escape(b['nome']), tutto):
                m = re.search(r'.{0,60}\b%s\b.{0,60}' % re.escape(b['nome']), tutto)
                problemi.append('livello %d: la bottega di livello 2 %s compare: «%s»' % (l, b['nome'], m.group(0).replace('\n', ' ')))
            for v in b['voci']:
                s = v.get('spoiler', sb) or 0
                scoperta = (v.get('scopre') or v.get('missione')) in fatti
                if scoperta:
                    continue
                nome = v.get('nome') or v.get('menu') or ''
                if not nome or len(nome) < 6:
                    continue
                if (l == 0 and s >= 1) or (l == 1 and s >= 2):
                    if nome.lower() in tutto.lower():
                        i = tutto.lower().index(nome.lower())
                        problemi.append('livello %d: la voce di spoiler %d «%s» di %s compare: «%s»' % (l, s, nome, b['nome'], tutto[max(0, i - 60):i + 80].replace('\n', ' ')))
                if l == 1 and s == 1 and v.get('descrizione') and v['descrizione'][:30].lower() in tutto.lower():
                    problemi.append('livello 1: la descrizione della voce di spoiler 1 «%s» di %s compare' % (nome, b['nome']))
        parole = {0: ['Snilwit', 'Armageddon', 'fuoco fatuo', 'Giri di denaro', 'difetti dell', 'per i soci', 'fino a 21', 'Nim'],
                  1: ['Armageddon', 'fuoco fatuo', 'I giri di denaro', 'difetti dell\'originale', 'per i soci', 'fino a 21', 'abbraccio', 'Wanda'],
                  2: []}[l]
        for p in parole:
            if re.search(r'\b%s' % re.escape(p), tutto):
                m = re.search(r'.{0,80}\b%s.{0,80}' % re.escape(p), tutto)
                problemi.append('livello %d: «%s» compare: «%s»' % (l, p, m.group(0).replace('\n', ' ')))
        print('=== livello %d%s: %d problemi, console %s' % (l, ' (ricerca «%s»)' % cerca if cerca else '', len(problemi), r.get('console')))
        for p in problemi:
            print('   ' + p)
        esito |= bool(problemi)
    return esito


if __name__ == '__main__':
    sys.exit(main())
