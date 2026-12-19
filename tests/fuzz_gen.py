import json,os,random,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
R=random.Random(7)
def etape(ok): return {"t":"e","c":"q","ok":ok,"iu":R.randint(0,2),"er":R.randint(0,2),**({"ans":"12"} if ok else {})}
def defi(i,typ=None):
    n=R.choice([1,4,6]);nok=R.randint(0,n)
    d={"id":i,"type":typ or ["flash","semaine","grand"][sum(map(ord,i))%3],"niv":"college","t":"T"+i,"debut":"2026-12-%02d"%(sum(map(ord,i))%19+1),"statut":"termine" if nok==n else "en_cours",
       "etapes":[etape(k<nok) for k in range(n)],"journal":[],"maj":R.choice([1000,2000,3000]),"err":R.randint(0,3)}
    if R.random()<.3: d["soum"]={"statut":R.choice(["brouillon","attente","soumis","verifie","retenu","refuse"]),"sid":R.choice([None,5]),"texte":"x"}
    return d
def etat():
    ids=["a%d"%k for k in range(R.randint(0,8))]
    s={"hist":{"2026-12-%02d"%R.randint(1,19):{"f":R.randint(0,3),"e":R.randint(0,3),"l":R.randint(0,4)} for _ in range(R.randint(0,5))},
       "badges":{R.choice(["premier","serie3","flash10","grand"]):"2026-12-%02d"%R.randint(1,19) for _ in range(R.randint(0,3))},
       "chap":{R.choice(["Thalès","Fraction","Suites"]):R.randint(0,12) for _ in range(R.randint(0,3))},"niv":{R.choice(["college","lycee"]):1 for _ in range(R.randint(0,2))},
       "hh":{str(R.randint(8,21)):R.randint(1,9) for _ in range(R.randint(0,4))}}
    for k in ["nflash","netapes","nindices","nexpl","nfin","nparfait","nsansind","nlog5","nlog6","npart","nlignes","persev","marathon","carnet","mur"]:
        if R.random()<.8: s[k]=R.randint(0,30)
    if R.random()<.3: s["futur"]=R.randint(1,5)
    d=[defi(i) for i in ids]
    if R.random()<.15: d+= [defi("f%03d"%k,"flash") for k in range(R.randint(70,100))]
    cars=[{"id":"c%d"%k,"maj":R.choice([10,20,30]),"lignes":[{"t":"1+1"}]*R.randint(0,3)} for k in range(R.randint(0,3))]
    e={"v":2,"carnets":cars,"cur":R.choice([None,"c0","c1","zz"]),"niveau":R.choice(["college","lycee","univ"]),"defis":d,"suivi":s,"xpj":{"d":R.choice(["","2026-12-01","2026-12-05"]),"n":R.randint(0,40)},
       "sid":R.choice(["","abc","xyz"]),"cpt":{"semaine":R.randint(0,6),"grand":R.randint(0,3)}}
    if R.random()<.7: e["classeMem"]=R.choice(["","5ème"])
    return e
pairs=[(etat(),etat()) for _ in range(400)]
# cas particuliers : états vides / incomplets
pairs+=[({},{}),({"defis":[]},etat()),(etat(),{}),({"suivi":None,"defis":"x"},etat())]
json.dump(pairs,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'_build','pairs.json'),'w'))
