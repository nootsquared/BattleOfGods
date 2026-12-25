"""How bodies ring when they are struck: wood, bronze, stone; and what falls after."""
from sound_lib import *
WOOD=[(74,.34),(131,.26),(203,.2),(318,.14),(497,.09)]; BRONZE=[(49,2.6),(83,2.3),(127,1.9),(171,1.6),(259,1.1),(367,.8),(541,.5),(803,.3)]; STONE=[(58,.30),(97,.24),(163,.17),(287,.11),(455,.07)]
def ring(m,src,at,db,fs,amps=None,semi=0,g=None,ln=.15,d=None):    # the body behind a blow rings with its own pitches
    x=src if isinstance(src,np.ndarray) else raw(src); c=pk(x); x=fade(x[max(0,c-300):c+int(ln*R)],.001,.03); s=2**(semi/12); r=modes(x,[f*s for f,_ in fs],[t for _,t in fs],amps,1,g); r=r*np.exp(-np.arange(len(r))/R/d) if d else r; put(m,nrm(r),at,db)
def rubble(m,at,T,db,semi=-5,lo=70,hi=5000,ids=(567249,567251,608957),g=None):    # stones and earth coming down after it, each at its own size
    for j,i in enumerate(ids): lay(m,i,at+.18*j,db-2.5*j,.12,T,semi-2*j,lo,hi,T*.42)
