# -*- coding: utf-8 -*-
"""La version de buildozer.spec, celle de version_appli.py (rapports de bugs) et celle du CHANGELOG doivent être identiques."""
import os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = re.search(r"(?m)^version\s*=\s*(\S+)", open(os.path.join(R, "buildozer.spec"), encoding="utf-8").read()).group(1)
code = re.search(r'VERSION_APPLI\s*=\s*"([^"]+)"', open(os.path.join(R, "version_appli.py"), encoding="utf-8").read()).group(1)
assert spec == code, "buildozer.spec = %s mais version_appli.py = %s" % (spec, code)
ch = open(os.path.join(R, "CHANGELOG.md"), encoding="utf-8").read()
assert ("## %s" % spec) in ch, "CHANGELOG.md ne mentionne pas la version %s" % spec
print("OK version %s cohérente (buildozer.spec, version_appli.py, CHANGELOG.md)" % spec)
