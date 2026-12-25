# finds letters from the wrong script, duplicate lines, and length outliers
import re,unicodedata as u,collections,statistics as st
DEV='DEVANAGARI'
S=dict(sa=DEV,hi=DEV,mag=DEV,bho=DEV,mai=DEV,ne=DEV,mr=DEV,kok=DEV,doi=DEV,sd=DEV,brx=DEV,bn='BENGALI',**{'as':'BENGALI','or':'ORIYA'},gu='GUJARATI',pa='GURMUKHI',ta='TAMIL',te='TELUGU',kn='KANNADA',ml='MALAYALAM',ur='ARABIC',ks='ARABIC',sat='OL',mni='MEETEI',tr='LATIN',en='LATIN')
N=dict(ch=DEV,sh=DEV,th=DEV,ce='LATIN',se='LATIN',te='LATIN')
def load(d):
    for p in '1234':
        cur=None
        for l in open(f'{d}/{p}.txt'):
            l=l.rstrip('\n')
            if l.startswith('# '): cur=l[2:]
            elif '|' in l: k,v=l.split('|',1); yield cur,k,v
seen=collections.defaultdict(list); L=collections.defaultdict(list)
for d,T in (('data',S),('notes',N)):
    for c,k,v in load(d):
        for ch in set(v):
            if u.category(ch)[0] in 'LM':
                n=u.name(ch,'?')
                if not n.startswith(T[k]) and not n.startswith('COMBINING') and ch not in '\u200c\u200d': print('SCRIPT',d,c,k,ch,n)
        if '  ' in v or v!=v.strip(): print('SPACE',d,c,k)
        if v.count('“')!=v.count('”') or v.count('"')%2: print('QUOTE',d,c,k)
        seen[d,k,v].append(c); L[d,k].append((len(v),c))
for (d,k,v),c in seen.items():
    if len(c)>1: print('DUP',d,k,c,v[:50])
for (d,k),x in L.items():
    if d=='notes': m=st.mean(a for a,_ in x); print(d,k,'mean',round(m),'min',min(x),'max',max(x))
