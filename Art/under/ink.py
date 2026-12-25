"""flat light, soft haze, ink lines: the same recipe as the game's screen effect"""
import numpy as np,cv2,sys
for n in sys.argv[1:]:
    d=np.load(f"shots/{n}.npz"); al,di,z,nm,ao=[d[k].astype(np.float32) for k in ("al","di","z","nm","ao")]; di=di[...,0]; z=z[...,0]; ao=ao[...,0]; sky=z>1500; h,w=z.shape; al=np.nan_to_num(al)
    al=cv2.medianBlur(al,3); b=cv2.bilateralFilter(np.clip(di,0,4),7,.5,3)
    lit=np.clip((b-.28)/.10,0,1)*.62+np.clip((b-.62)/.10,0,1)*.38; o=cv2.GaussianBlur(np.clip(ao,0,1),(0,0),2.2); o=np.clip(o*1.12,0,1)
    sh=np.array([.40,.37,.46]); su=np.array([1.12,1.0,.84]); amb=(.45+.55*o)[...,None]; c=al*(sh*(1-lit[...,None])*amb*1.12+su*lit[...,None]*(.8+.2*o[...,None]))
    g=np.linspace(0,1,h)[:,None,None]; S=(np.array([.16,.30,.52])*(1-g)+np.array([.62,.66,.68])*g)*np.ones((h,w,1)); hz=1-np.exp(-np.minimum(z,900)/(2600 if n in ('air','top') else 900)); c=c*(1-hz[...,None])+np.array([.60,.50,.42])*hz[...,None]
    iz=1/np.maximum(z,.1); L=np.abs(cv2.Laplacian(iz,cv2.CV_32F,ksize=1))/iz; ed=np.clip((L-.035)/.05,0,1)
    gx=np.abs(np.roll(nm,1,1)-nm).sum(2)+np.abs(np.roll(nm,1,0)-nm).sum(2); en=np.clip((gx-.55)/.4,0,1)*np.clip(1.25-z/130,0,1); e=np.maximum(ed*np.clip(1.5-z/320,.25,1),en*.75); e[sky]=0; e=cv2.dilate(e,np.ones((2,2)))
    c[sky]=S[sky]; e=cv2.GaussianBlur(e,(0,0),.6)[...,None]; c=c*(1-e*.88)+np.array([.030,.018,.020])*e*.88
    c=np.clip(c*1.22,0,None); c=c/(1+c*.16); o_=np.clip(c,0,1)**(1/2.2); g_=o_.mean(2,keepdims=True); o_=np.clip(g_+(o_-g_)*1.1,0,1); cv2.imwrite(f"shots/{n}.png",(o_[...,::-1]*255).astype(np.uint8)); print(n,round(float(np.median(di)),2))
