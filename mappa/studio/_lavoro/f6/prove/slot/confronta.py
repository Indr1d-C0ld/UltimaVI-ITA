"""confronta.py VIVO.json CARTELLA_SAVEGAME : confronta lo stato di ScummVM dopo il caricamento dello slot
«Salvataggio Originale» (vivo.json, N:misc/live_state.cpp) con cio' che legge dello stesso SAVEGAME il
lettore dei salvataggi originali (mappa/salvataggi.py, riassunto()) piu' le letture di prepara.py (lingua
gargoyle a 0x1c4f, posizioni, flag, inventari dei blocchi). Una riga per voce: uguale o DIVERSO."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prepara  # noqa: E402

vivo = json.load(open(sys.argv[1]))
att = prepara.attese(sys.argv[2])
data, ora = att['gioco'].split()
esiti = []


def voce(nome, a, b, breve=True):
    esiti.append(a == b)
    if breve or a != b:
        print('%-11s %s  ScummVM=%s  DOS=%s' % (nome, 'uguale ' if a == b else 'DIVERSO', a, b))
    else:
        print('%-11s uguale  (%d voci)' % (nome, len(a) // 2 if isinstance(a, str) else len(a)))


voce('posizione', [vivo['x'], vivo['y'], vivo['z']], [att['x'], att['y'], att['z']])
voce('data', vivo['data'], data)
voce('ora', vivo['ora'], ora)
voce('karma', vivo['karma'], att['karma'])
voce('gargoyle', vivo['gargoyle'], att['gargoyle_dos'])
voce('avatar', vivo['nome'], att['avatar'])
voce('ritratto', vivo['ritratto'], att['ritratto'])
voce('compagnia', [[m['n'], m['nome'], m['liv']] for m in vivo['compagnia']],
     [[m['n'], m['nome'], m['liv']] for m in att['compagnia']])
voce('posizioni', {m['n']: [m['x'], m['y'], m['z']] for m in vivo['compagnia']},
     {a: list(p) for a, p in att['posizioni'].items()})
voce('flag', vivo['flag'], att['flag'], False)
# inventario di vivo.json: [oggetto, qualita', quantita', attore, impugnato] (add_objects), contenuti dopo il contenitore
inv_vivo = {}
for o, qual, qty, a, imp in vivo['inventario']:
    inv_vivo.setdefault(a, []).append([o, qty | (qual << 8), imp])
inv_dos = {a: [[o, q, imp] for o, q, dentro, imp in lst] for a, lst in att['inventari'].items()}
for a in sorted(inv_dos):
    voce('inventario %d' % a, inv_vivo.get(a), inv_dos[a], False)
print('ESITO:', 'tutto uguale' if all(esiti) else '%d voci diverse' % esiti.count(False))
