"""Court-circuit au bout des fils de J8, avec D6 = VS-30BQ100-M3 (is, n, rs ajustes sur 3 A et 6 A a 25 C). Usage : python3 diode_D6.py sortie.csv"""
import re,subprocess,sys,numpy as np,pathlib
S=pathlib.Path(__file__).resolve().parents[3]/'HYDRA_POWER_V6_1/Simulations';t0=next(S.glob('05*/entrees/sortie_auxiliaire_1uH_schottky.cir')).read_text();ng=next(S.glob('17*/entrees/ngrun.py'))
import os;os.makedirs('/tmp/prr',exist_ok=True)
R=[]
for L in(3e-7,1e-6,3e-6):
  for resr in(.02,.05):
   for rs,m in((.03,'is=1.9e-11 n=1.05 rs=0.03'),):
    t=re.sub(r'^lf prot x \S+',f'lf prot x {L}',t0,flags=re.M);t=re.sub(r'^rcb prot cb \S+',f'rcb prot cb {resr}',t,flags=re.M)
    t=re.sub(r'^\.model (\w+) D\(.*$',lambda q:f'.model {q[1]} D({m} bv=100 cjo=300p)',t,flags=re.M);t=re.sub(r'^ds 0 prot DS','vd 0 dx 0\nds dx prot DS',t,flags=re.M);t=re.sub(r'^wrdata .*','wrdata o.txt v(prot) i(vd)',t,flags=re.M);open('/tmp/prr/a.cir','w').write(t)
    subprocess.run([sys.executable,str(ng),'a.cir'],cwd='/tmp/prr',capture_output=True,text=True,timeout=60)
    a=np.loadtxt('/tmp/prr/o.txt');T,v,I=a[:,0],a[:,1],np.clip(a[:,3],0,None);mx=I.max();w=I>mx/2
    R.append((L*1e6,resr,round(v.min(),2),round(mx,1),round(np.sum(np.diff(T)*I[1:]**2),3)))

import csv
w=csv.writer(open(sys.argv[1],'w',encoding='utf-8-sig',newline=''));w.writerow(['fil_uH','resistance_condensateurs_ohm','carte_min_V','courant_D6_max_A','I2t_D6_A2s']);w.writerows(R)
