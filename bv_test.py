# -*- coding: utf-8 -*-
import sys, re, importlib, collections
from bv_core import REG, R, tirer
mods = sys.argv[1:] or ["bv_c6"]
for m in mods:
    importlib.import_module(m)
r = R(1)
mal = 0
for cle, L in sorted(REG.items()):
    errs, uniq, ok = [], set(), 0
    for i in range(len(L)):
        for _ in range(4):
            try:
                vid, tit, (e, c, f, x) = tirer(cle, r, i, fd=r.randint(1, 4))
                bad = (c in f) or len(set(f)) != len(f) or len(f) < 1 or any(re.search(r"\bnan\b",str(z)) or re.search(r"\bNone\b",str(z)) for z in (e, c, x, *f)) or (not e) or (not x)
                if bad:
                    errs.append((vid, e[:60], c, f))
                uniq.add(e)
                ok += 1
            except Exception as ex:
                errs.append((L[i][0], repr(ex)))
    flag = "OK " if (len(L) >= 50 and not errs) else "!! "
    print("%s%-60s variantes=%3d  énoncés distincts=%4d  erreurs=%d" % (flag, cle, len(L), len(uniq), len(errs)))
    for e in errs[:3]:
        print("     ", e)
    mal += bool(errs) or len(L) < 50
print("chapitres à revoir :", mal)
