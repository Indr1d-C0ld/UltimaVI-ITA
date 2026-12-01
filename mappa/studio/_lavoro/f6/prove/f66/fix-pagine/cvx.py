#!/usr/bin/env python3
"""F6.6, correzione delle pagine (9/10/2026): gli strumenti del collaudatore (../col-pagine: cv.py, spoiler_libro.py,
popup.py) tali e quali, ma sulle porte e nella cartella di scratch di chi corregge, per non toccare il banco del
collaudatore se e' ancora acceso.

    python3 cvx.py cv avvia|stato ...|spoiler N|spesa ...|vai ...|chiudi
    python3 cvx.py spoiler [0,1,2] [--cerca PAROLA]
    python3 cvx.py popup 'index.php?ora=10#0/6/379/406' 'Anya ' ...

php su 127.0.0.1:8992, chromium CDP 9592; SCRATCH: CV_SCRATCH, di serie scratchpad/f66/fix-pagine.
"""
import os
import sys

COL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'col-pagine')
os.environ.setdefault('CV_SCRATCH', '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f66/fix-pagine')
sys.path.insert(0, os.path.abspath(COL))
import cv  # noqa: E402

cv.PORTA, cv.CDP = 8992, 9592

if __name__ == '__main__':
    c = sys.argv[1]
    sys.argv = [c] + sys.argv[2:]
    if c == 'cv':
        cv.main()
    elif c == 'spoiler':
        import spoiler_libro
        sys.exit(spoiler_libro.main())
    elif c == 'popup':
        import popup
        popup.main()
    else:
        print(__doc__)
