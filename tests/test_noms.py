import re,glob,os
os.chdir(os.path.join(os.path.dirname(__file__),'..'))
ui=glob.glob('*_ui.py')+['main.py','en_ligne.py']
src=''.join(open(f,encoding='utf-8').read() for f in ui)
dup=set(re.findall(r'^    def (\w+)\(self',src,re.M))&set(re.findall(r'\bself\.(\w+) = (?!None)',src))
assert not dup,dup
print("OK noms")
