import sys,plan,numpy as np,importlib
def run(edits,s=(0,-100),n=(0,104),A=(-62,3),B=(70,3.5)):
    src=open("plan.py").read()
    for a,b in edits: assert a in src,a; src=src.replace(a,b)
    import types; m=types.ModuleType("plan"); m.__file__=plan.__file__; exec(compile(src,"plan","exec"),m.__dict__); sys.modules["plan"]=m; sys.modules.pop("measure",None); import measure as M
    G=M.graph(); d=[M.dijkstra(G,indices=M.at(p),return_predecessors=True) for p in (s,n)]; o=[round(float(q[0][M.at(p)])/6,1) for q in d for p in (A,B,(-5,0))]
    def via(q,p):
        i=M.at(p); z=[]
        yy,xx=np.where(M.W)
        while i>=0: k=M.A[yy[i],xx[i]]; nm=plan.AREAS[k][0] if k>=0 else "?"; (z.append(nm) if not z or z[-1]!=nm else 0); i=q[1][i]
        return ">".join(z[::-1])
    return o,[via(d[0],A),via(d[0],B),via(d[1],A),via(d[1],B)]
if __name__=="__main__":
    print(run([])); print(run([],B=(67,3)))
    print(run([('S(60,-44,65,-38.5); ','S(68,-46,73,-41); ')],B=(67,3)))
    print(run([('(56,-29)],0),("Cross"','(52,-29)],0),("Cross"'),('S(60,-44,65,-38.5); ','S(68,-46,73,-41); ')],B=(67,3)))
