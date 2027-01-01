"""Impulsions dans R15 (10 ohms). Usage : python3 resistance_R15.py sortie.csv. Lit les circuits de HYDRA_POWER_V6_1/Simulations, etapes 05 et 17."""
import re,subprocess,sys,pathlib,numpy as np
S=pathlib.Path(__file__).resolve().parents[3]/'HYDRA_POWER_V6_1/Simulations';ng=S/'17_Bilan_general/entrees/ngrun.py'
import os;os.makedirs('/tmp/prr',exist_ok=True)
L=list((S/'05_Inversion_surtensions/entrees').glob('*corrig*.cir'))+list((S/'17_Bilan_general/entrees/circuits').glob('*corrigee.cir'))
R=[]
for f in L:
    t=f.read_text()
    if 'rsn' not in t: continue
    for c in('3.3e-06','4.4e-06'):
        u=re.sub(r'^csn in sn \S+','csn in sn '+c,t,flags=re.M);u=re.sub(r'^wrdata .*','wrdata o.txt v(in) v(sn)',u,flags=re.M)
        open('/tmp/prr/x.cir','w').write(u)
        subprocess.run([sys.executable,str(ng),'x.cir'],cwd='/tmp/prr',capture_output=True,timeout=120)
        a=np.loadtxt('/tmp/prr/o.txt');T=a[:,0];v=a[:,3];P=v*v/10;m=np.r_[True,np.diff(T)>0];T,P=T[m],P[m];E=np.trapezoid(P,T)
        w=np.sum(np.diff(T)[P[1:]>P.max()/2]);R.append((f.stem,c,round(P.max(),1),round(E*1e3,2),round(E/P.max()*1e6,1)))

import csv
w=csv.writer(open(sys.argv[1],'w',encoding='utf-8-sig',newline=''));w.writerow(['cas','condensateurs_F','puissance_max_R15_W','energie_mJ','duree_equivalente_us']);w.writerows(R)
