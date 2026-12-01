"""Prova delle due modifiche al cronista su un oggetto finto (non tocca il progetto)."""
import sys, json, types
sys.path.insert(0, '/data/claude/ultima6/mappa')
import cronista as C
S = '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f6/missioni'
cat = json.load(open(S + '/web/dati/catalogo.json'))
gen = json.load(open('/data/claude/ultima6/mappa/web/dati/traguardi_generali.json'))
RUNE = list(range(242, 250))

def nuovo_posseduti_n(self, c):
    pos = self.mem['posseduti']
    if c.get('coppie'):
        return C.Cronista.posseduti_n(self, c)
    lista = {o for o in c.get('obj') or [] if C.intero(o) is not None}
    avute = set(pos.get('obj') or []) | (set(self.mem.get('oggetti') or []) & C.OGGETTI_CHIAVE)
    return len(lista & avute), len(lista)

def nuovo_raccogli(self):
    C.Cronista.raccogli_condizioni(self)
    for q in self.catalogo.get('quest', []):
        for pa in q.get('passi', []):
            for c in C.nodi(pa['condizione']):
                if c.get('tipo') == 'posseduti' and isinstance(c.get('obj'), list):
                    self.da_possedere |= {o for o in c['obj'] if C.intero(o) is not None}

def finto(gen_trag):
    f = object.__new__(C.Cronista)
    f.catalogo = cat
    f.traguardi = gen_trag
    f.traguardi_carriera = []
    return f

cond = next(p for q in cat['quest'] if q['id'] == 'missione_avatar' for p in q['passi'] if p['id'] == 'otto_rune')['condizione']
# 1) raccogli_condizioni: senza traguardi che chiedono le rune (g_rune_* ancora 'oggetti'), le rune entrano solo con la modifica
f = finto([t for t in cat['traguardi']])
C.Cronista.raccogli_condizioni(f); print('da_possedere, oggi:', sorted(f.da_possedere & set(RUNE)))
f = finto([t for t in cat['traguardi']]); nuovo_raccogli(f); print('da_possedere, con la modifica:', sorted(f.da_possedere & set(RUNE)))
# 2) posseduti_n: partita di prima della F6, con le otto rune nella memoria 'oggetti' ma mai in 'posseduti'
f.mem = {'posseduti': {'obj': [], 'coppie': []}, 'oggetti': RUNE + [87, 74]}
print('otto_rune oggi:', C.Cronista.posseduti_n(f, cond), ' con la modifica:', nuovo_posseduti_n(f, cond))
f.mem = {'posseduti': {'obj': [242, 243, 244], 'coppie': []}, 'oggetti': [245, 246, 247, 248, 249]}
print('meta in posseduti e meta in oggetti:', nuovo_posseduti_n(f, cond))
f.mem = {'posseduti': {'obj': [], 'coppie': []}, 'oggetti': [242, 243, 244, 245]}
print('quattro rune (g_rune_4):', nuovo_posseduti_n(f, {'tipo': 'posseduti', 'obj': RUNE, 'min': 4}))
