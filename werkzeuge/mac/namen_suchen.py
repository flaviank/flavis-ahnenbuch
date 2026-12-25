# Unscharfe Namenssuche im erkannten Text. Aufruf: namen_suchen.py TEXTDATEI name1 name2 (Kleinbuchstaben)
import sys,re,difflib
names=sys.argv[2:]
def norm(s):return re.sub(r'[^a-zäöüß]','',s.lower())
hits=[]
for l in open(sys.argv[1],encoding='utf-8'):
    if '\t' not in l:continue
    pg,t=l.split('\t',1)
    for w in set(re.split(r'[\s~|]+',t)):
        n=norm(w)
        if len(n)<5:continue
        for q in names:
            r=max(difflib.SequenceMatcher(None,n,q).ratio(),0)
            if r>=0.66:hits.append((round(r,2),q,pg,w))
best={}
for h in hits:
    k=(h[1],h[2])
    if k not in best or best[k][0]<h[0]:best[k]=h
for h in sorted(best.values(),key=lambda x:(x[1],-x[0]))[:60]:print(*h)
