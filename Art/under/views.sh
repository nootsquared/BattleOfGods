#!/bin/bash
# one picture of every area. views.sh tag [which...]
declare -A V=([court]="-20,-72,1.8,55,4,85" [columns]="-48,-55,1.8,205,4,88" [gallery]="-92,-46,7.3,95,-3,80" [a]="-47,14,4.3,200,3,85" [passage]="-41,-9,4.2,10,-4,85" [middle]="-16,-3,1.8,20,8,88" [cells]="-15,-37,1.8,180,3,80" [left]="-10,-57,1.8,90,3,80" [hall]="10,48,3.8,215,0,62" [balcony]="40,-4,6.3,100,-2,85" [cages]="38,-62,1.8,8,3,88" [wheel]="66,-36,1.8,70,6,85" [b]="52,9,1.8,-35,4,85" [tunnel]="100,-14,1.8,95,2,80" [street]="-36,60,3.8,18,3,85" [asteps]="-50,66,3.8,-118,2,85" [bsteps]="52,56,3.8,-55,2,80" [gate]="0,20,1.8,80,4,80" [drain]="24,-16,.0,0,3,80" [south]="0,-86,6.6,90,-7,88" [north]="0,86,8.2,-90,-9,85")
t=$1; shift; L=("$@"); [ ${#L[@]} = 0 ] && L=(court columns gallery a passage middle cells left hall balcony cages wheel b tunnel street asteps bsteps gate drain north)
A=(); for k in "${L[@]}"; do A+=("${V[$k]}"); done; bash /c/BattleOfGods/Art/map/look.sh $t "${A[@]}" | tail -1
