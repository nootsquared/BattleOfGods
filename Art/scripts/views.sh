#!/bin/bash
# views.sh : the fixed set of arena views, three at a time
export W=1600 HH=900 LG=0; L=${*:-g1 g2 gate gateside smoke sky}
declare -A V=([g1]="0/0/170/-14/40/80" [g2]="3000/1500/170/-22/120/80" [gate]="9500/0/250/6/0/60" [gateside]="11600/180/200/22/20/75" [smoke]="8000/2000/300/16/10/55" [sky]="0/0/300/70/40/95" [road]="6500/150/190/-20/170/80")
for v in $L; do ( export X="-HeroCam=${V[$v]}"; bash demo.sh cam$v | grep -v "HERO" ) & [ $(jobs -r | wc -l) -ge 3 ] && wait -n; done; wait
