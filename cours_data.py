# -*- coding: utf-8 -*-
"""
cours_data.py — cours de « Mes cours » (rédigés à partir des documents OMNIMATH envoyés) + fusion avec les fiches de classe de l'appli.

Un cours = {"id", "classe", "module", "periode", "titre", "tags", "cartes": [(étiquette, texte_avec_$maths$, style), ...]}
Les cartes sont affichées par AndroidMathWebView.set_document(titre, cartes) (rendu KaTeX).
"""
import unicodedata


def _norm(s):
    s = unicodedata.normalize("NFD", str(s).lower())
    return "".join(ch for ch in s if unicodedata.category(ch) != "Mn")


def C(id_, classe, module, periode, titre, tags, cartes):
    return {"id": id_, "classe": classe, "module": module, "periode": periode, "titre": titre, "tags": tags, "cartes": cartes}


COURS = []

# =============================================================== Algèbre linéaire 2 — Réduction des endomorphismes
COURS.append(C("al2_reduction", "2éme année", "Algèbre linéaire 2", "Semestre 3", "Réduction des endomorphismes (Chapitre 2)",
    "diagonalisation trigonalisation jordan valeurs propres polynome minimal caracteristique cayley hamilton endomorphisme",
    [("Objectif du chapitre", "Réduire un endomorphisme $u$ d'un espace $E$ de dimension finie $n$, c'est trouver une base dans laquelle sa matrice est la plus simple possible : diagonale (idéal), triangulaire supérieure, ou formée de blocs de Jordan. C'est utile pour calculer $A^k$, $e^{tA}$ et résoudre des suites ou systèmes différentiels linéaires.", ""),
     ("1. Polynômes d'endomorphismes", "Pour $P(X)=\\sum_{k=0}^{d}a_kX^k$ et $u\\in\\mathcal L(E)$ : $P(u)=a_0\\,\\mathrm{Id}_E+a_1u+\\dots+a_du^d$ (avec $u^0=\\mathrm{Id}_E$).\nAttention : le terme constant $a_0$ devient $a_0\\mathrm{Id}_E$. Exemple : $P=X^2-3X+2\\Rightarrow P(u)=u^2-3u+2\\,\\mathrm{Id}_E$.\n\n**Propriétés.** $(P+Q)(u)=P(u)+Q(u)$ ; $(PQ)(u)=P(u)\\circ Q(u)=Q(u)\\circ P(u)$ (deux polynômes en $u$ commutent toujours) ; si $A=\\mathrm{Mat}_{\\mathcal B}(u)$ alors $\\mathrm{Mat}_{\\mathcal B}(P(u))=P(A)$.", ""),
     ("Polynôme annulateur et polynôme minimal", "$P$ est **annulateur** de $u$ si $P(u)=0$. En dimension finie $n$, $(\\mathrm{Id},u,\\dots,u^{n^2})$ est liée dans $\\mathcal L(E)$ (dimension $n^2$) : il existe donc un polynôme annulateur non nul.\n\nIl existe un unique polynôme unitaire de degré minimal annulant $u$ : le **polynôme minimal** $\\mu_u$. Et : $P(u)=0\\iff\\mu_u\\mid P$.", ""),
     ("Lemme de décomposition des noyaux", "Si $P_1,\\dots,P_r$ sont deux à deux premiers entre eux et $P=\\prod P_i$ alors\n$$\\ker P(u)=\\bigoplus_{i=1}^{r}\\ker P_i(u).$$\nLa condition « premiers entre eux » est indispensable (avec $P_1=P_2=X$ la somme n'est pas directe).", ""),
     ("2. Éléments propres", "$\\lambda$ est **valeur propre** de $u$ s'il existe $x\\neq0$ avec $u(x)=\\lambda x$ ; $x$ est un **vecteur propre**. Le **sous-espace propre** est $E_\\lambda=\\ker(u-\\lambda\\mathrm{Id})\\neq\\{0\\}$ et le **spectre** est l'ensemble des valeurs propres.\n• $0$ n'est jamais vecteur propre, mais $0$ peut être valeur propre (ssi $u$ non injectif).\n• Les sous-espaces propres associés à des valeurs propres distinctes sont en somme directe : un endomorphisme a au plus $n$ valeurs propres.\n• Si $P(u)=0$ ($P\\neq0$) alors toute valeur propre est racine de $P$ (car $P(u)x=P(\\lambda)x$).", ""),
     ("Polynôme caractéristique, Cayley-Hamilton", "$\\chi_A(X)=\\det(A-XI_n)$. Les valeurs propres sont exactement ses racines.\nMultiplicité algébrique $m_\\lambda$ = ordre de la racine ; multiplicité géométrique $=\\dim E_\\lambda$ ; on a toujours $1\\le\\dim E_\\lambda\\le m_\\lambda$.\n\n**Théorème de Cayley-Hamilton.** $\\chi_u(u)=0$. Donc $\\mu_u\\mid\\chi_u$ et ils ont les mêmes racines.", ""),
     ("3. Diagonalisation", "$u$ est diagonalisable s'il existe une base de vecteurs propres ($A=PDP^{-1}$). Équivalences :\n1. $u$ diagonalisable ;\n2. $E=\\bigoplus_\\lambda E_\\lambda$, i.e. $\\sum\\dim E_\\lambda=n$ ;\n3. $\\chi_u$ scindé et $\\dim E_{\\lambda_i}=m_i$ pour chaque $i$ ;\n4. $u$ admet un polynôme annulateur scindé à racines simples (i.e. $\\mu_u$ scindé à racines simples).\nCondition suffisante : $n$ valeurs propres distinctes (la réciproque est fausse : $\\mathrm{Id}$).", ""),
     ("Trigonalisation", "$u$ est trigonalisable $\\iff\\chi_u$ est scindé sur $\\mathbb K$. Sur $\\mathbb C$, toute matrice est trigonalisable. Sur $\\mathbb R$, il faut que toutes les racines complexes soient réelles.", ""),
     ("Applications", "• Puissances : $A=PDP^{-1}\\Rightarrow A^k=PD^kP^{-1}$ ; sinon $T=D+N$ ($N$ nilpotente) et formule du binôme, ou division de $X^k$ par $\\chi_A$.\n• Suites couplées $X_{k+1}=AX_k\\Rightarrow X_k=A^kX_0$.\n• Exponentielle : $e^{tA}=\\sum\\frac{t^k}{k!}A^k=Pe^{tT}P^{-1}$ ; solution de $X'=AX$, $X(0)=X_0$ : $X(t)=e^{tA}X_0$.", ""),
     ("4. Réduction de Jordan", "Si $\\chi_u=(-1)^n\\prod(X-\\lambda_i)^{m_i}$, le **sous-espace caractéristique** est $N_{\\lambda_i}=\\ker(u-\\lambda_i)^{m_i}$ ; $E=\\bigoplus N_{\\lambda_i}$, $\\dim N_{\\lambda_i}=m_i$, et $u-\\lambda_i$ y est nilpotent.\n\n**Bloc de Jordan** $J_p(\\lambda)$ : $\\lambda$ sur la diagonale, $1$ sur la surdiagonale. Tout endomorphisme à $\\chi$ scindé est semblable à une matrice diagonale de blocs de Jordan (unique à l'ordre près).\n\n**Structure des blocs pour $\\lambda$ :** somme des tailles $=m_\\lambda$ ; nombre de blocs $=\\dim E_\\lambda$ ; taille du plus grand bloc $=$ exposant de $(X-\\lambda)$ dans $\\mu_u$.\nPour un bloc de taille 3 : $v=u-\\lambda$, choisir $e_3\\in\\ker v^3\\setminus\\ker v^2$, puis $e_2=v(e_3)$, $e_1=v(e_2)$.", ""),
     ("Exercice 1 (corrigé)", "$u^3-4u^2+u+6\\,\\mathrm{Id}=0$.\n1) $u\\circ\\left(-\\tfrac16u^2+\\tfrac23u-\\tfrac16\\mathrm{Id}\\right)=\\mathrm{Id}$ donc $u$ est bijectif et $u^{-1}=-\\tfrac16u^2+\\tfrac23u-\\tfrac16\\mathrm{Id}$.\n2) $P=X^3-4X^2+X+6=(X+1)(X-2)(X-3)$ : $\\mathrm{Sp}(u)\\subset\\{-1,2,3\\}$.\n3) Facteurs deux à deux premiers entre eux, donc $E=\\ker(u+\\mathrm{Id})\\oplus\\ker(u-2\\mathrm{Id})\\oplus\\ker(u-3\\mathrm{Id})$ : $u$ est diagonalisable.", "ok"),
     ("Exercice 2 (corrigé)", "$A=\\begin{pmatrix}3&1&-1\\\\0&2&0\\\\1&1&1\\end{pmatrix}$.\n1) $\\chi_A=-(X-2)^3$, $\\mathrm{Sp}=\\{2\\}$ ; $A-2I=\\begin{pmatrix}1&1&-1\\\\0&0&0\\\\1&1&-1\\end{pmatrix}$ donc $E_2$ : $z=x+y$, $\\dim E_2=2<3$ : trigonalisable mais **non diagonalisable**.\n2) $(A-2I)^2=0$ et $A-2I\\neq0$ donc $\\mu_A=(X-2)^2$ ; 3 = 2 + 1 : $J=\\begin{pmatrix}2&1&0\\\\0&2&0\\\\0&0&2\\end{pmatrix}$.\n3) $e_2=(0,0,1)$, $e_1=(A-2I)e_2=(-1,0,-1)$, $e_3=(0,1,1)$ ; $P=\\begin{pmatrix}-1&0&0\\\\0&0&1\\\\-1&1&1\\end{pmatrix}$.\n4) $J=2I+K$, $K^2=0$ : $J^n=2^nI+n2^{n-1}K$, d'où $A^n=2^{n-1}\\begin{pmatrix}n+2&n&-n\\\\0&2&0\\\\n&n&2-n\\end{pmatrix}$ et $e^{tA}=e^{2t}\\begin{pmatrix}t+1&t&-t\\\\0&1&0\\\\t&t&1-t\\end{pmatrix}$.", "ok"),
     ("Exercice 3 (corrigé)", "Avec la même matrice et $U_0=(1,2,0)$ :\n• Suites : $U_n=A^nU_0$ donne $x_n=(3n+2)2^{n-1}$, $y_n=2^{n+1}$, $z_n=3n\\cdot2^{n-1}$.\n• Système différentiel : $X(t)=e^{tA}X_0$ donne $x(t)=(3t+1)e^{2t}$, $y(t)=2e^{2t}$, $z(t)=3te^{2t}$.", "ok")]))

# =============================================================== Analyse 3 — suites et séries de fonctions
COURS.append(C("an3_suites_series", "2éme année", "Analyse 3", "Semestre 3", "Suites et séries de fonctions : cours et corrigé du TD",
    "convergence simple uniforme normale suites de fonctions series de fonctions continuite integration terme a terme sup norme csa",
    [("Rappels essentiels", "**[C1] CVS** : on fixe $x$ et on étudie $\\lim f_n(x)$.\n**[C2] CVU** sur $I$ : $\\sup_{x\\in I}|f_n(x)-f(x)|\\to0$ (pour une série : $\\sup|R_N|\\to0$).\n**[C3] Non-CVU** : s'il existe $(x_n)\\in I$ avec $|f_n(x_n)-f(x_n)|\\not\\to0$.\n**[C4] CVN** : $\\sum\\|u_n\\|_\\infty<\\infty\\Rightarrow$ CVU.\n**[C5] Continuité** : $f_n$ continues + CVU $\\Rightarrow f$ continue (par contraposée : limite simple discontinue $\\Rightarrow$ pas de CVU).\n**[C6] CSSA** : $a_n\\ge0$ décroissante vers $0$ $\\Rightarrow\\sum(-1)^na_n$ converge et $|R_N|\\le a_{N+1}$.\n**[C7] Intégration** : continues + CVU sur un segment $\\Rightarrow$ on peut intervertir $\\lim/\\int$ ou $\\sum/\\int$.", ""),
     ("Ex. 1 : $f_n(x)=\\frac{x}{n+x}$", "Limite simple $0$. CVU sur tout segment $[a,b]$ ($\\sup\\le\\frac{M}{n-M}$). Pas de CVU sur $[0,+\\infty[$ : avec $x_n=n$, $f_n(n)=\\frac12$.\n⚠️ Limite simple nulle $\\not\\Rightarrow$ CVU.", "ok"),
     ("Ex. 2 : $f_n(x)=\\frac{nx}{1+n^2x^2}$", "Limite simple $0$. Avec $x_n=\\frac1n$ : $f_n(x_n)=\\frac12$, donc pas de CVU sur $[0,+\\infty[$ (le sup global vaut exactement $\\frac12$). Sur $[a,+\\infty[$ ($a>0$) : $f_n$ décroît pour $n\\ge1/a$ et $\\sup=f_n(a)\\sim\\frac1{na}\\to0$ : CVU.\nAstuce : poser $u=nx$, point critique $u=1$.", "ok"),
     ("Ex. 3 : $\\sum x(1-x)^n$ sur $[0,2[$", "Pour $x\\in]0,2[$ : $|1-x|<1$ et $S(x)=x\\cdot\\frac{1}{x}=1$ ; $S(0)=0$. $S$ est discontinue en $0$ alors que les $u_n$ sont continues : **pas de CVU** (aussi $R_N(x_N)=\\frac12$ pour $x_N=1-2^{-1/(N+1)}$).\nIntégration sur $[0,1]$ : $\\int_0^1S=1$ et $\\int_0^1x(1-x)^ndx=\\frac1{n+1}-\\frac1{n+2}$, somme télescopique $=1-\\frac1{N+2}\\to1$ : l'interversion est valable (termes positifs) même sans CVU.", "ok"),
     ("Ex. 4 : $f_n(x)=\\sin(nx)e^{-nx^2}+\\sqrt{1-x^2}$", "Limite simple $\\sqrt{1-x^2}$ sur $[-1,1]$. CVU sur $[a,1]$ ($a>0$) car $|f_n-f|\\le e^{-na^2}$. Pas de CVU sur $[0,1]$ : avec $x_n=\\frac1{\\sqrt n}$, $|f_n(x_n)-f(x_n)|=\\frac{|\\sin\\sqrt n|}{e}$ ne tend pas vers $0$ (il existe une infinité de $n$ avec $\\sin\\sqrt n\\ge\\frac{\\sqrt2}2$).\nAstuce : $x_n=1/\\sqrt n$ neutralise $e^{-nx^2}$.", "ok"),
     ("Ex. 5 : $\\sum xe^{-nx}$", "$S(x)=\\frac{x}{1-e^{-x}}$ pour $x>0$, $S(0)=0$. CVN sur $[a,+\\infty[$ : $\\|u_n\\|=ae^{-na}$ (série géométrique). Pas de CVU sur $[0,+\\infty[$ : $\\lim_{0^+}S=1\\neq S(0)=0$.", "ok"),
     ("Ex. 6 : $f_n(x)=\\ln(1+e^{-nx})$", "Domaine de CVS $[0,+\\infty[$ ; $f(0)=\\ln2$, $f(x)=0$ si $x>0$ : pas de CVU (limite discontinue). Pour la série : $\\ln(1+u)\\le u$ donne $0<f_n\\le(e^{-x})^n$ : CVS sur $]0,+\\infty[$, CVN sur $[a,+\\infty[$, donc $S$ continue sur $]0,+\\infty[$ ; chaque $f_n$ décroît donc $S$ est décroissante.", "ok"),
     ("Ex. 7 : $\\sum(-1)^n\\frac{x^2+n}{n^2}$ sur $[0,1]$", "$f_n=(-1)^n\\frac{x^2}{n^2}+\\frac{(-1)^n}{n}$ : CVS (Riemann + série alternée). $a_n(x)=\\frac{x^2+n}{n^2}$ positive, décroissante, $\\to0$ : $|R_N(x)|\\le a_{N+1}(x)\\le\\frac{N+2}{(N+1)^2}\\to0$ : **CVU**. Mais $\\|f_n\\|_\\infty=\\frac{1+n}{n^2}\\ge\\frac1n$ : pas de CVN, et pas de convergence absolue.\n⚠️ CVU $\\not\\Rightarrow$ CVN.", "ok")]))

# =============================================================== Analyse 2 — séries numériques
COURS.append(C("an2_series", "1ére année", "Analyse 2", "Semestre 2", "Séries numériques (leçon et exercices)",
    "series numeriques geometrique harmonique riemann comparaison d'alembert cauchy integrale convergence divergence",
    [("Définitions", "La série $\\sum u_n$ converge si la suite des sommes partielles $S_N=\\sum_{n=n_0}^{N}u_n$ a une limite finie. **Condition nécessaire** : si $\\sum u_n$ converge alors $u_n\\to0$ (réciproque fausse !).", ""),
     ("Séries géométriques", "$\\sum_{n\\ge0}ar^n$ converge $\\iff|r|<1$, de somme $\\frac{a}{1-r}$ ; si $|r|\\ge1$ ($a\\neq0$) elle diverge.\nEx. $\\sum(\\tfrac12)^n=2$ ; $\\sum_{n\\ge1}3\\left(-\\tfrac23\\right)^{n-1}=\\frac{3}{1+2/3}=\\frac95$.", ""),
     ("Série harmonique et séries de Riemann", "$\\sum\\frac1n$ diverge. $\\sum\\frac1{n^p}$ converge $\\iff p>1$. Ex. $\\sum\\frac1{n^2}$ converge ; $\\sum\\frac1{\\sqrt n}$ diverge ($p=\\frac12$).", ""),
     ("Séries à termes positifs : critères", "1. **Comparaison** : $0\\le a_n\\le b_n$ et $\\sum b_n$ converge $\\Rightarrow\\sum a_n$ converge (et réciproquement pour la divergence).\n2. **Comparaison par limite** : $\\frac{a_n}{b_n}\\to L\\in]0,+\\infty[$ : même nature.\n3. **d'Alembert** : $L=\\lim\\frac{a_{n+1}}{a_n}$ ; $L<1$ converge, $L>1$ diverge, $L=1$ on ne conclut pas.\n4. **Cauchy** : $L=\\lim\\sqrt[n]{a_n}$ (même règle).\n5. **Intégrale** : $a_n=f(n)$, $f$ positive décroissante : $\\sum a_n$ et $\\int^{+\\infty}f$ ont même nature.", ""),
     ("Exemples résolus", "• $\\sum\\frac{1}{n^2+1}$ converge ($\\le\\frac1{n^2}$).\n• $\\sum\\frac{2n+1}{n^2+3n+1}$ diverge ($\\sim\\frac2n$, limite $2$ avec $\\frac1n$).\n• $\\sum\\frac{2^n}{n!}$ converge : $\\frac{a_{n+1}}{a_n}=\\frac{2}{n+1}\\to0$.\n• $\\sum\\left(\\frac{n}{2n+1}\\right)^n$ converge : $\\sqrt[n]{a_n}=\\frac{n}{2n+1}\\to\\frac12$.\n• $\\sum_{n\\ge2}\\frac{1}{n\\ln^2n}$ converge : $\\int_2^{+\\infty}\\frac{dx}{x\\ln^2x}=\\frac1{\\ln2}$.", "ok"),
     ("Exercices (à chercher)", "Ex. 1 : nature et somme de $\\sum(\\frac34)^n$, $\\sum_{n\\ge1}(-0{,}5)^n$, $\\sum2^n$.\nEx. 2 : nature de $\\sum\\frac1{n^3}$, $\\sum\\frac1{\\sqrt[3]n}$, $\\sum1$.\nEx. 3 : $\\sum\\frac{n}{n^3+1}$, $\\sum\\frac{n!}{3^n}$, $\\sum\\left(\\frac{n+1}{2n-1}\\right)^n$.\n(Réponses : ex. 1 : converge vers $4$ ; converge vers $-\\frac13$ ; diverge. Ex. 2 : converge ; diverge ; diverge. Ex. 3 : converge (comparaison avec $\\frac1{n^2}$) ; diverge ($\\frac{a_{n+1}}{a_n}=\\frac{n+1}{3}\\to+\\infty$) ; converge (Cauchy : limite $\\frac12$).)", "")]))

# =============================================================== Probabilités 1
COURS.append(C("pr1_conditionnelles", "2éme année", "Probabilités 1", "Semestre 3", "Probabilités conditionnelles, probabilités totales et Bayes",
    "probabilites conditionnelles bayes totales composees independance formule demonstration partition",
    [("Probabilité conditionnelle", "Si $P(B)>0$ : $P(A\\mid B)=\\dfrac{P(A\\cap B)}{P(B)}$. L'application $P_B$ est une probabilité ; $P(\\bar A\\mid B)=1-P(A\\mid B)$.\nSi $A,B$ indépendants (de probabilités non nulles) : $P(A\\mid B)=P(A)$ et $P(B\\mid A)=P(B)$.", ""),
     ("Probabilités composées", "$P(A\\cap B)=P(A\\mid B)P(B)=P(B\\mid A)P(A)$.\nFormule générale : $P(A_1\\cap\\dots\\cap A_n)=P(A_1)P(A_2\\mid A_1)P(A_3\\mid A_1\\cap A_2)\\cdots P(A_n\\mid A_1\\cap\\dots\\cap A_{n-1})$.", ""),
     ("Probabilités totales", "Si $(B_i)_{i\\in I}$ est un système complet d'événements (deux à deux incompatibles, de réunion $\\Omega$, de probabilités non nulles) : $P(A)=\\sum_iP(A\\mid B_i)P(B_i)$.\n*Démonstration :* $A=\\bigcup(A\\cap B_i)$ (réunion disjointe) puis $\\sigma$-additivité et probabilités composées.", ""),
     ("Théorème de Bayes", "$P(B_{i_0}\\mid A)=\\dfrac{P(A\\mid B_{i_0})P(B_{i_0})}{\\sum_{j}P(A\\mid B_j)P(B_j)}$.\nCas de deux hypothèses : $P(B\\mid A)=\\dfrac{P(A\\mid B)P(B)}{P(A\\mid B)P(B)+P(A\\mid\\bar B)P(\\bar B)}$.\n\n*Preuve en 4 étapes :* (1) définition de $P(B_i\\mid A)$ avec $P(A)>0$ ; (2) numérateur $P(B_i\\cap A)=P(B_i)P(A\\mid B_i)$ ; (3) dénominateur par les probabilités totales (indice muet $j$) ; (4) substitution.", ""),
     ("Vocabulaire", "$P(B_i)$ : probabilité **a priori** ; $P(A\\mid B_i)$ : **vraisemblance** ; $P(A)$ : **évidence** (constante de normalisation) ; $P(B_i\\mid A)$ : probabilité **a posteriori**.\nÀ ne pas oublier : vérifier $P(A)>0$ et $P(B_i)>0$, justifier que $(B_j)$ est une partition, distinguer l'indice fixe $i$ et l'indice de sommation $j$.", "ok")]))

COURS.append(C("pr1_lois_continues", "2éme année", "Probabilités 1", "Semestre 3", "Les lois continues (uniforme, exponentielle, normale)",
    "lois continues densite repartition esperance variance uniforme exponentielle normale gauss loi centree reduite",
    [("Variables à densité", "$f\\ge0$, continue sauf en un nombre fini de points, $\\int_{-\\infty}^{+\\infty}f=1$. $F(x)=\\int_{-\\infty}^xf$ ; $P(a\\le X\\le b)=F(b)-F(a)$ ; $P(X=a)=0$ (inégalités larges ou strictes : même résultat).\n$\\mathbb E(X)=\\int xf$, $\\mathbb V(X)=\\mathbb E(X^2)-\\mathbb E(X)^2$ ; $\\mathbb E(aX+b)=a\\mathbb E(X)+b$, $\\mathbb V(aX+b)=a^2\\mathbb V(X)$.\nEx. $f(x)=3x^2$ sur $[0,1]$ : $F(x)=x^3$, $\\mathbb E=\\frac34$, $\\mathbb V=\\frac35-\\frac9{16}=\\frac3{80}$.", ""),
     ("Loi uniforme $\\mathcal U([a,b])$", "Densité $\\frac1{b-a}$ sur $[a,b]$ ; $P(c\\le X\\le d)=\\frac{d-c}{b-a}$ ; $\\mathbb E=\\frac{a+b}2$ ; $\\mathbb V=\\frac{(b-a)^2}{12}$.\nBus toutes les 20 min : $X\\sim\\mathcal U([0,20])$, $P(X\\le5)=\\frac14$, $\\mathbb E=10$, $\\mathbb V=\\frac{100}3$.", ""),
     ("Loi exponentielle $\\mathcal E(\\lambda)$", "Densité $\\lambda e^{-\\lambda x}$ ($x\\ge0$) ; $F(x)=1-e^{-\\lambda x}$ ; $P(X>x)=e^{-\\lambda x}$ ; $\\mathbb E=\\frac1\\lambda$ ; $\\mathbb V=\\frac1{\\lambda^2}$.\n**Absence de mémoire** : $P(X>s+t\\mid X>s)=P(X>t)$.\nAmpoule de moyenne $1000$ h : $\\lambda=0{,}001$ ; $P(X>2000)=e^{-2}\\approx0{,}1353$ ; médiane $1000\\ln2\\approx693{,}1$ h.", ""),
     ("Loi normale $\\mathcal N(m,\\sigma^2)$", "Densité $\\frac{1}{\\sigma\\sqrt{2\\pi}}e^{-\\frac{(x-m)^2}{2\\sigma^2}}$ ; $\\mathbb E=m$, $\\mathbb V=\\sigma^2$. On centre et réduit : $Z=\\frac{X-m}{\\sigma}\\sim\\mathcal N(0,1)$, et $\\Phi(-z)=1-\\Phi(z)$.\n$P(|X-m|\\le\\sigma)\\approx68{,}27\\%$ ; $2\\sigma$ : $95{,}45\\%$ ; $3\\sigma$ : $99{,}73\\%$.\nTailles $\\mathcal N(170,6^2)$ : $P(X\\le176)=\\Phi(1)\\approx0{,}8413$ ; $P(164\\le X\\le182)=\\Phi(2)-\\Phi(-1)\\approx0{,}8185$ ; taille dépassée par $5\\%$ : $170+6\\times1{,}645\\approx179{,}87$ cm.", ""),
     ("Questions types du jury", "• Pourquoi $P(X=a)=0$ sans que l'événement soit impossible ? Une infinité non dénombrable de valeurs : l'aire d'un point est nulle.\n• Pourquoi centrer-réduire ? La densité $e^{-x^2/2}$ n'a pas de primitive usuelle : on se ramène à $\\mathcal N(0,1)$ tabulée.\n• Absence de mémoire : un appareil qui fonctionne encore n'a pas « vieilli ».", "")]))

# =============================================================== Informatique de base 1 — langage C
COURS.append(C("ib1_c_resume", "1ére année", "Informatique de base 1", "Semestre 1", "Langage C : résumé du cours (formats, opérateurs, boucles, tableaux, chaînes)",
    "langage c printf scanf operateurs boucles tableaux chaines cxxdroid programmation",
    [("Structure d'un programme et compilation", "Fichier source `.c` → préprocesseur (`#include`, `#define`) → compilateur (objet `.o`) → éditeur de liens → exécutable. Avec gcc : `gcc -Wall prog.c -o prog`.\nProgramme minimal : `#include <stdio.h>` puis `int main(void){ printf(\"Bonjour!\\n\"); return 0; }`.\nSéquences d'échappement : `\\n` `\\t` `\\r` `\\b` `\\a` `\\\\` `\\\"` `\\'` `\\0`.", ""),
     ("Types et formats", "char (1 octet) · short (2) · int (4) · long (4 ou 8) · float (4) · double (8). Constantes : `#define PI 3.14159` (sans `;`) ou `const float pi = 3.14;`.\nprintf : `%c` char, `%d`/`%i` int, `%f` float, `%lf` double (obligatoire en scanf), `%ld` long, `%s` chaîne, `%u`, `%x`, `%e`, `%p`, `%%`. Largeur/précision : `%4d`, `%10.3f`, `%.2f`.\nscanf passe l'**adresse** : `scanf(\"%d %f\", &i, &k);`. Pour une ligne, préférer `fgets(ch, sizeof(ch), stdin)` à `gets`.", ""),
     ("Opérateurs et priorités", "`/` : division entière si deux entiers (`7/2==3`), réelle sinon ; `%` : reste ; cast `(float)a/b`. `++x` incrémente puis utilise ; `x++` utilise puis incrémente. Affectations composées `+= -= *= /= %=`.\nComparaisons `== != < <= > >=`, logiques `&& || !` (vrai = non nul, résultat 1 ou 0).\nPriorités : `()` > `! ++ -- (type)` > `* / %` > `+ -` > `< <= > >=` > `== !=` > `&&` > `||` > `=`.", ""),
     ("Conditions et boucles", "`if (c) {…}`, `if … else …`, `else if`, `switch (x){ case v: …; break; default: …}`.\n`for (init; cond; pas)` (nombre connu), `while (cond)` (0 à N fois), `do {…} while (cond);` (au moins 1 fois, contrôle de saisie). `break` quitte la boucle, `continue` passe à l'itération suivante.", ""),
     ("Tableaux et chaînes", "Indices de `0` à `N-1` ; `T1 = T2` interdit (copie élément par élément) ; matrice `M[lignes][colonnes]` parcourue par deux boucles. Une chaîne est un tableau de `char` terminé par `'\\0'`.\n`<string.h>` : `strlen strcpy strncpy strcat strncat strcmp strncmp` ; `<stdlib.h>` : `atoi atol atof` ; `<ctype.h>` : `tolower toupper isspace`.", ""),
     ("Pratique sur téléphone (Cxxdroid)", "Enregistre en `.c`, utilise la barre de symboles (`; { } < > & %`) et saisis les valeurs de `scanf` dans la console. Privilégie `fgets` à `gets`/`fflush(stdin)`.", "ok")]))

COURS.append(C("ib1_c_exercices", "1ére année", "Informatique de base 1", "Semestre 1", "Langage C : 20 exercices corrigés avec objectifs",
    "exercices corriges langage c programmes factorielle tableaux matrice palindrome permutation",
    [("Ex. 1 — Somme de 3 entiers (printf/scanf)", "```\n#include <stdio.h>\nint main(void){ int a,b,c;\n scanf(\"%d %d %d\",&a,&b,&c);\n printf(\"%d + %d + %d = %d\\n\",a,b,c,a+b+c);\n return 0; }\n```", ""),
     ("Ex. 2 — Quotient, reste, quotient réel", "`a / b` (division entière), `a % b` (reste), `(float)a / b` (division réelle). Pour $a=7,b=4$ : 1, 3, 1.75.", ""),
     ("Ex. 3 — Permutation circulaire", "`temp = a; a = b; b = c; c = temp;`", ""),
     ("Ex. 4 — Code ASCII", "`scanf(\" %c\", &c); code = c; printf(\"%d\", code);` — l'espace avant `%c` ignore le saut de ligne restant.", ""),
     ("Ex. 5 — Pré/post incrémentation", "`a = 12, c = 9 ; b = ++a + c` → a=13, b=22, c=9. Puis `b = a * c--` → b=117 puis c=8. (Éviter `a + ++a + c` : comportement indéfini.)", ""),
     ("Ex. 6 à 10 — Conditions", "`if (temperature > 19.0) printf(\"Il fait beau!\");`\nparité : `if (x % 2 != 0) … else …`\nmême signe : `if (a*b > 0) {échanger} else {a=a+b ; b=a*b}` (avec variables temporaires)\neau : `if (T <= 0) glace; else if (T < 100) liquide; else vapeur;`\njour : `switch (N) { case 1: … break; … default: … }`.", ""),
     ("Ex. 11 à 12 — Boucles", "Contrôle de saisie : `do { scanf(\"%d\",&n); } while (n < 0);`\nFactorielle : `fac = 1; for (i = 1; i <= n; i++) fac *= i;` (`0! = 1`).", ""),
     ("Ex. 13 à 15 — Tableaux 1D", "Somme / min / max : initialiser `min = max = T[0]`.\nMoyenne et filtre : `if (T[i] > 10) tsup[possup++] = T[i]; if (T[i] < 10) tinf[posinf++] = T[i];`\nInversion sur place : `for (i = 0, j = N-1; i < j; i++, j--) { aide = T[i]; T[i] = T[j]; T[j] = aide; }`", ""),
     ("Ex. 16 — Fusion de deux tableaux triés", "`while (IA<N && IB<M) { if (A[IA] < B[IB]) C[IC++] = A[IA++]; else C[IC++] = B[IB++]; }` puis recopier le reste de A ou de B.", ""),
     ("Ex. 17 — Matrice 7×5", "Deux boucles imbriquées (`i` lignes, `j` colonnes) pour la somme, le maximum et le minimum, avec `min = max = M[0][0]`.", ""),
     ("Ex. 18 à 20 — Chaînes", "Longueur sans `strlen` : parcourir jusqu'à `'\\0'`. Suppression des `'e'` par tassement : `if (txt[i] != 'e') txt[j++] = txt[i]; txt[j] = '\\0';`. Inversion de casse : `tolower`/`toupper`. Palindrome : comparer `s[i]` et `s[j]` avec `i` croissant et `j` décroissant ; ordre alphabétique avec `strcmp`.", "ok")]))

# =============================================================== Algorithmique — TD1
COURS.append(C("algo_td1", "1ére année", "Algorithmique", "Semestre 2", "TD1 d'algorithmique : énoncés et corrigés",
    "algorithmique td pseudo code div mod booleens conditions boucles tant que pour somme reduction categorie mois",
    [("Exercice 1 — valeurs des variables", "`a ← 7/2` = 3,5 · `b ← 7 Div 2` = 3 · `c ← 7 Mod 2` = 1 · `d ← 't' < 'w'` = Vrai · `e ← \"Maman\" > \"Papa\"` = Faux · `f ← (5 ≠ 2)` = Vrai · `g ← \"maman\" > \"Papa\"` = Vrai (minuscule « m » > majuscule « P » en ASCII) · `h ← Non(5=2)` = Vrai · `j ← (2<0) Ou (4<>4)` = Faux · `k ← 'A' < 'a'` = Vrai.", "ok"),
     ("Exercice 1 (suite) — expressions booléennes", "$x=2$ : `x = 2` · $x<6$ : `x < 6` · $x-2>7$ : `x > 9` · $0<x<3$ : `(x > 0) Et (x < 3)` · $3x>18$ : `x > 6` · `a OUex b` : `(a Ou b) Et Non(a Et b)` · `Non(x >= 0)` : `x < 0` · `Non(Note < 0 Ou Note > 20)` : `(Note >= 0) Et (Note <= 20)`.", "ok"),
     ("Exercice 2 — bases", "Bonjour : `Afficher(\"Bonjour\")`.\nProduit : `Lire(a,b) ; p ← a*b ; Afficher(p)`.\nÉchange : `Lire(A,B) ; T ← A ; A ← B ; B ← T ; Afficher(A,B)`.", ""),
     ("Exercice 3 — conditions", "Plus grand de trois : `max ← a ; Si b > max alors max ← b ; Si c > max alors max ← c ; Afficher(max)`.\nNote : `Si note > 10 alors Afficher(\"validé\") sinon Afficher(\"non validé\")`.\nValeur absolue : `Si x < 0 alors x ← -x`.", ""),
     ("Exercice 4 — boutique", "`Lire(HT) ; Si HT > 200000 alors HT ← HT*0,85 ; TTC ← HT*1,2 ; Afficher(TTC)` (réduction de 15 % puis TVA 20 %).", ""),
     ("Exercice 5 — catégories", "`Lire(age) ; Si age >= 6 et age <= 7 → poussin ; sinon si age <= 9 → pupille ; sinon si age <= 11 → minime ; sinon si age >= 12 → cadet`.", ""),
     ("Exercice 6 — boucles", "Mois : `Selon n : 1 → \"janvier\" ; 2 → \"février\" ; … ; 12 → \"décembre\"`.\nBonsoir 10 fois : `i ← 1 ; Tant que i <= 10 faire Afficher(\"Bonsoir\") ; i ← i+1`.\nNombre entre 10 et 20 : `Répéter Lire(n) ; Si n > 20 → \"Plus petit !\" ; Si n < 10 → \"Plus grand !\" jusqu'à n >= 10 et n <= 20`.\nDix suivants : `Pour i de n+1 à n+10 faire Afficher(i)`.\nSomme $1+\\dots+N$ : `S ← 0 ; i ← 1 ; Tant que i <= N faire S ← S+i ; i ← i+1` (résultat $\\frac{N(N+1)}2$) ; version `Pour i de 1 à N faire S ← S+i`.", "ok")]))


def tous_les_cours(fiches_latex=None, classes_menu=None):
    """Cours des documents + fiches de classe de l'appli (FICHES_LATEX : {classe: [(titre, texte), ...]})."""
    out = list(COURS)
    for cl, fiches in (fiches_latex or {}).items():
        for i, (titre, texte) in enumerate(fiches):
            out.append(C("fiche_%s_%d" % (cl, i), cl, "", "Fiches de classe", "%s — %s" % (cl, titre), _norm(titre + " " + cl), [(titre, texte, "")]))
    return out


def chercher(cours, requete):
    """Recherche insensible aux accents/majuscules dans titres, modules, tags et textes. Tous les mots doivent être présents."""
    mots = [m for m in _norm(requete).split() if m]
    if not mots:
        return list(cours)
    res = []
    for c in cours:
        tete = _norm("%s %s %s %s %s" % (c["titre"], c["module"], c["classe"], c["periode"], c["tags"]))
        corps = _norm(" ".join("%s %s" % (e, t) for e, t, _ in c["cartes"]))
        score = 0
        ok = True
        for m in mots:
            if m in tete:
                score += 3
            elif m in corps:
                score += 1
            else:
                ok = False
                break
        if ok:
            res.append((score, c))
    res.sort(key=lambda x: -x[0])
    return [c for _, c in res]
