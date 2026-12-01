#!/usr/bin/env python3
"""Correzione «sito» della F6.4 (9/10/2026): il Diario e la scheda dell'artigiano nel sito di prova di una partita vera
(ScummVM o originale: la copia del sito su cui ha girato il cronista vero), nel browser senza testa, ai tre livelli di
spoiler. Come prova_diario_snome.py e prova_scheda_artigiano.py del collaudo ScummVM (f6/prove/f62/col-scummvm/f64/), ma
con col_f64_fix.py (porte 8992/9592) e i controlli: «La Colomba di Cove» e «Le due sorelle» 3/3 e compiute, fuori da
«Cosa fare adesso», nessun indizio del loro primo passo; console pulita. Schermate in schermate/NOME_diario_N.png.

Uso: python3 diario_partita.py SCRATCH SITO NOME [--artigiano] [--senza-fili]
  (SCRATCH per il profilo di chromium; SITO la copia del sito; --artigiano: anche la scheda dell'artigiano a «Nessuno»,
  che si vede solo se nella partita lo si e' incontrato; --senza-fili: niente controlli sulle due missioni)
Scrive SCRATCH/diario_NOME.json; esce con 1 se un controllo non torna."""
import asyncio, json, os, subprocess, sys, time
SCRATCH, SITO, NOME = (os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3])
ARTIGIANO, FILI = '--artigiano' in sys.argv, '--senza-fili' not in sys.argv
sys.argv = [sys.argv[0], SCRATCH]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import col_f64_fix as C
import websockets

TITOLI = ('La Colomba di Cove', 'Le due sorelle')
VAGHI_PRIMI = ('Alla Taverna del Cinghiale Blu una cantastorie in rima aspetta qualcuno che non torna.',
               'Fra gli zingari della Via del Re una ragazza sente la mancanza della sorella.')


async def main():
    router = os.path.join(SCRATCH, 'router_diario.php')
    open(router, 'w').write(C.ROUTER)
    php = subprocess.Popen(['php', '-S', '127.0.0.1:%d' % C.PORTA, '-t', SITO, router], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL)
    chromium, out = None, {}
    try:
        time.sleep(1)
        chromium, ws_url = await C.avvia_browser()
        async with websockets.connect(ws_url, max_size=2 ** 26) as ws:
            pg = C.Pagina(ws)
            await pg.avvia()
            for livello in (0, 1, 2):
                C.imposta_spoiler(livello)
                d = await C.leggi_diario(pg)
                mm = {k: v for k, v in (d.get('missioni') or {}).items() if k in TITOLI}
                vv = {k: v for k, v in (d.get('voci') or {}).items() if k in ('colomba_di_cove', 'due_sorelle')}
                out[livello] = {'missioni': mm, 'adesso': vv, 'console': d.get('console')}
                for t in TITOLI if FILI else ():
                    m = mm.get(t) or {}
                    C.controlla(m.get('completa') and '3/3' in m.get('testo', ''), '%s, livello %d: «%s» 3/3 e compiuta'
                                % (NOME, livello, t))
                C.controlla(not vv or not FILI, '%s, livello %d: nessuna delle due fra «Cosa fare adesso» %s' % (NOME, livello, list(vv)))
                C.controlla((not FILI or not any(x in (d.get('adesso') or '') for x in VAGHI_PRIMI)) and not d.get('console'),
                            '%s, livello %d: niente indizi del primo passo, console pulita %s' % (NOME, livello,
                                                                                                d.get('console')))
                await pg.valuta("(function(){var e=document.getElementById('missioni');if(e)e.scrollIntoView({block:'start'});"
                                "return 1;})()")
                await asyncio.sleep(0.5)
                await C.scatta(pg, '%s_diario_%d' % (NOME, livello))
            C.imposta_spoiler(0)
            if ARTIGIANO:
                await pg.vai(C.BASE + '/personaggi.php#png=172')
                js = ("(function(){var n=document.getElementById('scheda-nome'),c=document.getElementById('scheda-corpo');"
                      "if(!n||!c||!c.innerText.trim())return null;var b=c.querySelector('blockquote.presentazione');"
                      "return {nome:n.textContent, presentazione:b?b.innerText:null};})()")
                r = await pg.aspetta(js, 25) or {}
                await asyncio.sleep(0.5)
                out['artigiano_0'] = r
                C.controlla('Ma non avere più motivo, ormai, di fabbricare manufatti.' in (r.get('presentazione') or '')
                            and not pg.errori, '%s, livello 0: la scheda dell\'artigiano come nella partita nuova (%r)'
                            % (NOME, r.get('presentazione')))
                await C.scatta(pg, '%s_scheda_172_0' % NOME)
        C.imposta_spoiler(1)
    finally:
        for p in (php, chromium):
            if p:
                p.terminate()
                try:
                    p.wait(10)
                except subprocess.TimeoutExpired:
                    p.kill()
    json.dump(out, open(os.path.join(SCRATCH, 'diario_%s.json' % NOME), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    no = [t for ok, t in C.CONTROLLI if not ok]
    print('%d controlli su %d' % (len(C.CONTROLLI) - len(no), len(C.CONTROLLI)))
    return 1 if no else 0


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
