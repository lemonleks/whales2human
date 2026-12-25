"""How far numbers move with the number of false months; author's moon.py. usage: python -I months.py aowl_20250916.txt"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import moon as m, numpy as np
day,cat,_,_=m.load(sys.argv[1]); bs=day.fit(('sperm','struck')); bt=cat.fit(('sperm',))['sperm'][0]
for k in (300,400,500,600,800):
    fs=m.false_months(k); S=[];K=[];C=[]
    for i,f in enumerate(fs):
        r=day.fit(('sperm','struck'),f,(i*7.3)%m.SYN); S.append(r['sperm'][0]);K.append(r['struck'][0]); C.append(cat.fit(('sperm',),f,(i*7.3)%m.SYN)['sperm'][0])
    S,K,C=map(np.array,(S,K,C)); Wd,Wc=np.linalg.inv(S.T@S/k),np.linalg.inv(C.T@C/k); A=np.linalg.inv(Wd+Wc)
    B=(A@(Wd@S.T+Wc@C.T)).T; b=A@(Wd@bs['sperm'][0]+Wc@bt); sd=np.sqrt((B**2).mean(0)); z=abs(b/sd).max()
    print(k,'daily p %.3f limit %.1f'%(m.Noise(S).p(bs['sperm'][0])[0],100*m.swing_limit(bs['sperm'][0],m.Noise(S).V)),'struck p %.3f'%m.Noise(K).p(bs['struck'][0])[0],'joined p %.3f z %.2f share %.3f'%(m.Noise(B).p(b)[0],z,(abs(B/sd).max(1)>=z).mean()),flush=True)
