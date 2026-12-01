#!/bin/bash
# archivia.sh NOME: a partita chiusa (svm.sh ferma NOME e cronstop NOME), copia in esiti/ il registro degli eventi
# (dalla tabella telemetria del cronista), le conversazioni (conv.py e testi_f64.py), la cronaca (cronaca.py --tutto),
# le conversazioni assorbite dal cronista (tabella conversazioni in .jsonl) e il diario in gioco.
Q=$(cd "$(dirname "$0")" && pwd)
S=${COL_SCRATCH:-/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f64/col-scummvm/svm}
N=$1
E=$Q/esiti
mkdir -p "$E"
R=$S/registro_$N; W=$S/sito_$N
# gli eventi dalla tabella telemetria del cronista (la copia continua dei SEG-*.jsonl ne perde qualcuno per la
# corsa col cronista, che li assorbe e li cancella)
python3 - "$W/privato/cronaca.sqlite" > "$E/eventi_$N.txt" <<'EOF2'
import sqlite3, sys
db = sqlite3.connect('file:%s?mode=ro' % sys.argv[1], uri=True)
for n, tipo, dati in db.execute("SELECT n, tipo, dati FROM telemetria WHERE tipo != 'comparsa' ORDER BY s, n"):
    print(n, tipo, dati)
EOF2
python3 "$Q/conv.py" "$R" > "$E/conv_$N.txt"
python3 - "$W/privato/cronaca.sqlite" > "$E/conversazioni_$N.jsonl" <<'EOF'
import json, sqlite3, sys
db = sqlite3.connect('file:%s?mode=ro' % sys.argv[1], uri=True)
for npc, righe in db.execute('SELECT npc, righe FROM conversazioni ORDER BY id'):
    print(json.dumps({'npc': npc, 'righe': json.loads(righe)}, ensure_ascii=False))
EOF
python3 "$Q/testi_f64.py" "$E/conversazioni_$N.jsonl" > "$E/testi_$N.txt"
python3 "$Q/cronaca.py" "$W" --tutto > "$E/cronaca_$N.txt"
python3 - "$W/privato/cronaca.sqlite" >> "$E/cronaca_$N.txt" <<'EOF'
import sqlite3, sys
db = sqlite3.connect('file:%s?mode=ro' % sys.argv[1], uri=True)
print('  passi:')
for r in db.execute('SELECT quest, passo, gioco FROM passi ORDER BY quest, passo'):
    print('    %s/%s [%s]' % r)
print('  conteggi karma e oro:')
for r in db.execute("SELECT metrica, k1, k2, n, somma FROM conteggi WHERE ambito='partita' AND lettura='storia' AND metrica IN ('karma','oro_speso','oro_ricevuto','scambi')"):
    print('    %s %s %s n=%s somma=%s' % r)
EOF
cp "$W/privato/diario_gioco.txt" "$E/diario_gioco_$N.txt" 2>/dev/null
cp "$W/privato/vivo.json" "$E/vivo_$N.json" 2>/dev/null
echo "archiviato in $E (*_$N.*)"
