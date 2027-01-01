"""Fabrique directives_padne.txt a partir de cas_de_courant.py. A lancer dans ce dossier, avec CARTE=chemin du .kicad_pcb."""
from cas_de_courant import CAS
L=['!padne COPPER conductivity=5.0243e7 plating=20u']
for n,c in CAS.items():
    pos=[[k,i] for k,i in c.items() if i>0]; neg=[[k,-i] for k,i in c.items() if i<0]
    a=b=0
    while a<len(pos) and b<len(neg):
        i=min(pos[a][1],neg[b][1])
        if i>1e-9: L.append('!padne CURRENT i=%.6gA f=%s.%s t=%s.%s'%(i,*neg[b][0],*pos[a][0]))
        pos[a][1]-=i; neg[b][1]-=i
        if pos[a][1]<1e-9: a+=1
        if neg[b][1]<1e-9: b+=1
    if n!='GND':
        k=next(iter(c)); L.append('!padne VOLTAGE v=0V p=%s.%s n=J1.1'%k)
open('directives.txt','w').write('\n'.join(L)+'\n')

import sys; sys.argv=['x','ZZZ']
import ir61; from cas_de_courant import CAS
from collections import Counter
smd={}
for (r,p),d in ir61.pads.items():
    if not d['tht'] and d['net']: smd.setdefault(d['net'],[]).append((r,p))
g=[k for k in smd['GND'] if k[0].startswith('C')][0]; print('ref GND',g)
L=[l for l in open('directives.txt').read().splitlines() if 'VOLTAGE' not in l]
for n,c in CAS.items():
    if n=='GND': continue
    k=[q for q in c if not ir61.pads[q]['tht']] or smd[n]
    print(n,k[0],end='; '); L.append('!padne VOLTAGE v=0V p=%s.%s n=%s.%s'%(*k[0],*g))
open('directives_padne.txt','w').write('\n'.join(L)+'\n')
