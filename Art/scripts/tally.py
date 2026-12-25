# how often each spell was used and how often it landed, over the last soak logs
import re,sys,glob,collections as c
N="Flame Snap Quake Fist Ice Tether Chain Volley Heaven Judge Seek Comet Smoke Swap Sanc Oracle Arrow Mend Light Renew Steal Wall Bronze Mirror Prints Eye Cry Borrow Cage Flip Still Blades Lash Recall Thunder Chariot Serpent Wave Brand Hands Star Statue".split()
h=c.defaultdict(lambda:[0,0,0.]); u=c.Counter()
for f in sys.argv[1:]:
    L=open(f,encoding="utf8",errors="ignore").read()
    for m in re.finditer(r"HERO tally (\d+) res (-?\d+) dmg ([\d.]+)",L):
        a=h[int(m[1])]; a[0 if m[2]=="0" else 1]+=1; a[2]+=float(m[3])
    m=re.findall(r"HERO duel used: (.*)",L)
    if m:
        for k,v in re.findall(r"(\w+) (\d+),",m[-1]): u[k]+=int(v)
print("used",dict(u))
for k in sorted(h): print(f"{N[k] if k<len(N) else 'bolt/'+str(k):10s} result0 {h[k][0]:3d} other {h[k][1]:3d} dmg {h[k][2]:.0f}")
