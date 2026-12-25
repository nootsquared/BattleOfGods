"""tiling 3D cloud density: R billowy base, G fine erosion, B weather map. 128^3 laid out as 16x8 tiles"""
import numpy as np; from scipy.spatial import cKDTree; from scipy.ndimage import zoom; from PIL import Image
N=128; r=np.random.default_rng(21); g=(np.arange(N)+.5)/N; P=np.stack(np.meshgrid(g,g,g,indexing='ij'),-1).reshape(-1,3)
def worley(c):
    q=(np.stack(np.meshgrid(*[np.arange(c)]*3,indexing='ij'),-1).reshape(-1,3)+r.random((c**3,3)))/c; d,_=cKDTree(q%1,boxsize=1).query(P,workers=6); return 1-np.clip(d*c,0,1).reshape(N,N,N)
def perlin(c):
    G=r.normal(size=(c,c,c,3)); G/=np.linalg.norm(G,axis=-1,keepdims=True); x=g*c; i=np.floor(x).astype(int); f=x-i; u=f*f*f*(f*(f*6-15)+10); out=0
    for a in(0,1):
        for b in(0,1):
            for e in(0,1):
                v=G[np.ix_((i+a)%c,(i+b)%c,(i+e)%c)]; dot=v[...,0]*(f-a)[:,None,None]+v[...,1]*(f-b)[None,:,None]+v[...,2]*(f-e)[None,None,:]; w=lambda t,k:(t if k else 1-t); out=out+dot*w(u,a)[:,None,None]*w(u,b)[None,:,None]*w(u,e)[None,None,:]
    return out
nz=lambda a:(a-a.min())/(a.max()-a.min())
pf=nz(sum(perlin(c)*.55**k for k,c in enumerate((4,8,16,32)))); wf=lambda c:worley(c)*.625+worley(c*2)*.25+worley(c*4)*.125
W=wf(5); base=np.clip((pf-(-(1-W)))/(1+(1-W))*1.0,0,1); base=nz(pf*.45+W*.75); fine=nz(wf(9)); wea=nz(sum(perlin(c)*.5**k for k,c in enumerate((3,6,12))))
eq=lambda a:(np.argsort(np.argsort(a.ravel()))/a.size).reshape(a.shape)      # flat histograms: coverage values mean what they say
V=(np.stack([eq(base),eq(fine)*.5+fine*.5,eq(wea)],-1)*255).astype('uint8'); im=np.zeros((8*N,16*N,3),'uint8')
for z in range(N): im[(z//16)*N:(z//16+1)*N,(z%16)*N:(z%16+1)*N]=V[:,:,z].transpose(1,0,2)
Image.fromarray(im).save(r"C:\BattleOfGods\Art\textures\T_CloudVol.png"); print("ok",im.shape)
