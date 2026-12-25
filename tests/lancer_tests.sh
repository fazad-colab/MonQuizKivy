#!/bin/sh
# Lance TOUS les tests. Prérequis : python3, node (+ `npm install jsdom` dans ce dossier), java 11+ avec le module jdk.compiler (JDK ou `java -m jdk.compiler/...`).
# Les tests serveur et le test de bout en bout nécessitent les fichiers du serveur à côté de ceux de l'application (voir README).
set -e
cd "$(dirname "$0")"
python3 construire.py
echo "--- 1. générateur de défis : toutes les questions validées par le vrai vérificateur"
node t_gen.js | head -3
echo "--- 2. problèmes et grands défis de toutes les classes (20 questions, réponses vérifiées)"
node t_grand.js | head -3
echo "--- 3. parcours complet dans la page (flash sur demande, grand défi, historique, trophées, synchro, nuage)"
node t_flow.js | tail -3
echo "--- 4. fusion de la progression : JavaScript = Python, idempotente, commutative"
python3 fuzz_gen.py && node fuzz_js.js && python3 fuzz_cmp.py
echo "--- 5. notifications Android (Java compilé avec des bouchons Android, faux serveur HTTP)"
R=../java/org/fazad/rappels
rm -rf _build/java && mkdir -p _build/java
java -m jdk.compiler/com.sun.tools.javac.Main -encoding UTF-8 -d _build/java $(find java/stubs -name "*.java") $R/Notifier.java $R/Politique.java $R/Rappels.java $R/RappelWorker.java $R/VeilleWorker.java $R/VerifWorker.java java/test/org/fazad/rappels/TestRappels.java
java -Dfile.encoding=UTF-8 -Dstdout.encoding=UTF-8 -cp _build/java org.fazad.rappels.TestRappels | tail -2
echo "--- 6. récompenses (boîte + défis) et bugs automatiques : serveur seul, puis application <-> vrai serveur"
python3 test_bepc.py 2>&1 | tail -3
python3 test_serveur_bugs_recompenses.py 2>&1 | grep -v SMTP | tail -1
python3 test_client_bugs_recompenses.py 2>&1 | grep -v SMTP | tail -1
echo "--- 7. correction d'exercices entiers (82 questions des sujets) ; scanner ; salle des rangs et profil (pages réelles + navigateur)"
python3 test_exercices.py 2>&1 | head -3
python3 test_pages_scanner.py 2>&1 | tail -1
python3 test_salle_profil.py 2>&1 | tail -1
