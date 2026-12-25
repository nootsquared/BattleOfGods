"""fetch single files out of the 100STYLE archive (Zenodo 8127870, CC BY 4.0) without the whole 1.5 GB"""
import io,sys,urllib.request,zipfile,os,concurrent.futures as cf
U="https://zenodo.org/api/records/8127870/files/100STYLE.zip/content"; OUT=r"C:\BattleOfGods\Art\mocap100"
class R(io.RawIOBase):
    def __init__(s): s.p=0; s.c={}; s.n=int(s.get(0,0)[1].split('/')[-1]); s.B=1<<19
    def get(s,a,b):
        q=urllib.request.Request(U,headers={"Range":f"bytes={a}-{b}","User-Agent":"python"}); r=urllib.request.urlopen(q,timeout=60); assert r.status==206; return r.read(),r.headers["Content-Range"]
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o; return s.p
    def readinto(s,b):
        n=min(len(b),s.n-s.p); 
        if n<=0: return 0
        k=s.p//s.B; o=s.p-k*s.B
        if k not in s.c: s.c[k]=s.get(k*s.B,min((k+1)*s.B,s.n)-1)[0]
        d=s.c[k][o:o+n]; b[:len(d)]=d; s.p+=len(d); return len(d)
def one(m): z=zipfile.ZipFile(io.BufferedReader(R(),1<<19)); d=z.read(m); f=os.path.join(OUT,os.path.basename(m)); open(f,"wb").write(d); return os.path.basename(m),len(d)//1000
if __name__=="__main__":
    z=zipfile.ZipFile(io.BufferedReader(R(),1<<19)); L=[i for i in z.infolist() if not i.is_dir()]
    if len(sys.argv)<2: print(len(L)); print(sorted({i.filename.split('/')[-2] for i in L if i.filename.endswith('.bvh')})); print([(i.filename,i.compress_size//1000) for i in L if 'Neutral' in i.filename or not i.filename.endswith('bvh')])
    else:
        w=[i.filename for i in L if os.path.basename(i.filename)[:-4] in sys.argv[1:]]
        with cf.ThreadPoolExecutor(4) as e: [print(*r) for r in e.map(one,w)]
