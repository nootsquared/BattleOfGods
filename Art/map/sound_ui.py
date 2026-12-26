"""What the menus and the hand feel like: stone, leather, parchment, iron, a drum. Nothing rings, nothing beeps, and a thing is only as loud as it is important. -> Art/ui/S_UI_*.wav"""
from sound_lib import *; import sys,re,json
import orchestra as o; O=SRC+"ui/S_UI_"; Z={}
def ui(n,lv,takes=1):
    def d(f):
        for k in range(takes): Z[n+(f"_{k+1}" if takes>1 else "")]=(lv,lambda k=k,f=f: f(k))
    return d
def skin(m,at,db,semi=0,hi=900,d=.05,key="bassdrum_hit_mf1"): x=new(len(m)/R,2); o.hit(x,key,at,0,semi,None,hi,d=d); put(m,x.mean(1),at-at,db)
def spots(i,n,gap=.12):     # where a recording is struck
    x=raw(i); e=env(x,.008); r=[]; 
    for j in np.argsort(-e[::64])*64:
        if all(abs(j-q)>gap*R for q in r): r.append(int(j))
        if len(r)==n: break
    return sorted(r)
def grab(m,i,k,at,db,pre=.004,post=.08,semi=0,lo=None,hi=None,d=None,n=6): c=spots(i,n)[k%n]; x=raw(i)[max(0,c-int(.03*R)):c+int((post+.03)*R*2)]; lay(m,x,at,db,pre,post,semi,lo,hi,d)
# touching: a glove passing over stone. You should notice it only when it is gone
@ui("Hover",-33,3)
def _(k): m=new(.11); grab(m,734550,k,.012,0,.01,.06,-3+k*.7,180,2600,.018); lay(m,503274,.014,-12,.004,.04,-5+k,150,1800,.012); return m
# choosing: a block of stone pressed home
@ui("Press",-22,2)
def _(k): m=new(.32); lay(m,503274,.008,0,.006,.2,-7-k,90,3800,.05); lay(m,364711,.010,-6,.004,.14,-6-k,120,3000,.035); skin(m,.008,-3,2,420,.05); grab(m,734550,k,.008,-10,.004,.06,-4,200,2400,.02); return m
# a page of the book: parchment, and the board it lies on
@ui("Open",-21)
def _(k): m=new(.75); lay(m,522185,.13,-3,.13,.35,-3,250,5200,.13); lay(m,202107,.10,-7,.10,.3,-4,220,4500,.12); lay(m,484906,.015,-5,.01,.3,-7,60,1800,.08); skin(m,.012,-2,0,300,.09); return m
@ui("Close",-22)
def _(k): m=new(.5); rev(m,522185,.15,-6,.14,-3,250,4500); lay(m,484906,.155,0,.012,.28,-5,60,2400,.08); skin(m,.155,-1,-2,320,.08); return m
# no: a flat hand on a shut door, twice
@ui("No",-22)
def _(k): m=new(.34); [(lay(m,"370203",t,db,.004,.12,-9,70,900,.035),skin(m,t,db-1,3,500,.035)) for t,db in((.008,-3),(.105,0))]; return m
# a spell is back: the blade shifts in its sheath. Quiet, because it happens all the time
@ui("Spell",-27)
def _(k): m=new(.42); lay(m,776203,.10,0,.09,.16,-4,300,4600,.06); skin(m,.115,-4,4,500,.05); lay(m,501015,.05,-14,.05,.2,-3,200,2500,.08); return m
# a thing put in its place: iron into leather, and the catch
@ui("Equip",-20)
def _(k): m=new(.5); lay(m,426326,.07,-5,.06,.12,-5,250,5200,.05); lay(m,702583,.12,-2,.05,.2,-5,150,4800,.06); lay(m,501015,.05,-9,.05,.25,-2,150,3000,.1); lay(m,503274,.135,-4,.004,.12,-9,80,2600,.04); skin(m,.135,-1,0,380,.07); return m
# ready: the foot of the spear comes down, the shield answers it, and the floor carries it away
@ui("ReadyUp",-14)
def _(k):
    m=new(2.2); x=new(2.2,2); o.drum(x,.03,0,1.4); o.note(x,"tb",(38,45),.03,.5,-9,2,(1,.5)); o.note(x,"tu",38,.03,.5,-9,1,(1,.5)); put(m,x.mean(1),0,3); lay(m,441373,.03,-2,.004,.4,-7,45,4200,.12); lay(m,"370203",.17,-6,.006,.5,-6,80,4200,.12); lay(m,841804,.17,-14,.006,.7,-4,150,4000,.14); lay(m,887408,.12,-15,.08,.35,-3,250,5000,.12); sub(m,.03,-1,115,36,.16); return wet(m,"vault",.2)
# three, two, one: one great drum, struck harder each time (the game turns it up)
@ui("Count",-14)
def _(k): m=new(1.5); x=new(1.5,2); o.drum(x,.012,0,1.6); o.timp(x,38,.012,-9); put(m,x.mean(1),0,2); sub(m,.012,-2,105,35,.16); lay(m,503274,.012,-11,.004,.1,-9,150,4000,.03); return wet(m,"vault",.2)
# you hit him: leather, meat, the edge of iron
@ui("Hit",-20,4)
def _(k): m=new(.2); grab(m,543698,k,.008,0,.004,.09,-3+k*.5,140,3400,.028); lay(m,733887,.008,-7,.004,.08,-3+k*.6,500,5200,.022); skin(m,.008,-1,5+k*.5,600,.035,"EthnicLargeMallet_hit_f_1"); return m
if __name__=="__main__":
    for n in sys.argv[1:] or Z:
        lv,f=Z[n]; x=nrm(f()); x=body(x,.75,2.6) if n[:3] in("Cou","Rea","Hit") else x; x=fade(F(x,42),.001,.03); e=abs(x); q=np.nonzero(e>e.max()*.0016)[0]; x=fade(x[:q[-1]+1],.0008,.02)
        for _ in range(4): x=soft(x*10**((lv-lufs(x))/20),.89)
        sf.write(O+n+".wav",x.astype('f4'),R,subtype="PCM_16"); P=abs(np.fft.rfft(x))**2; h=np.fft.rfftfreq(len(x),1/R); s=P.sum(); print(f"{n:9s} {len(x)/R:.2f}s loud {lufs(x):6.1f} peak {abs(x).max():.2f} centre {int((P*h).sum()/s)} under120 {P[h<120].sum()/s:.2f} over2k {P[h>2000].sum()/s:.3f}")
