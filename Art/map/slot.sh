# two engine slots, shared by everyone. Sourced.
R=/c/BattleOfGods/Saved; HELD=""
_try(){ local k=$R/ue.slot$1; if mkdir $k 2>/dev/null; then echo $$ > $k/pid; HELD="$HELD $1"; return 0; fi; if [ ! -f $k/pid ] && [ -n "$(find $k -maxdepth 0 -mmin +0.3 2>/dev/null)" ]; then rmdir $k 2>/dev/null; fi; if [ -f $k/pid ] && ! kill -0 $(cat $k/pid) 2>/dev/null; then rm -f $k/pid; rmdir $k 2>/dev/null; fi; return 1; }
_free(){ for h in $HELD; do rm -f $R/ue.slot$h/pid; rmdir $R/ue.slot$h 2>/dev/null; done; [ -n "$GATE" ] && { rm -f $R/ue.gate/pid; rmdir $R/ue.gate 2>/dev/null; }; }; trap _free EXIT
# LEAD=1 goes first
_yield(){ [ -z "$LEAD" ] && [ -f $R/ue.lead ] && kill -0 $(cat $R/ue.lead 2>/dev/null) 2>/dev/null; }
take_one(){ local w=0; [ -n "$LEAD" ] && echo $$ > $R/ue.lead; _one; [ -n "$LEAD" ] && rm -f $R/ue.lead; }
_one(){ local w=0; while true; do if _yield; then :; elif [ ! -d $R/ue.gate ] || ! kill -0 $(cat $R/ue.gate/pid 2>/dev/null) 2>/dev/null; then _try 1 && return; _try 2 && return; fi; sleep 2; w=$((w+2)); [ $w -gt 1800 ] && { echo "waited 30 min for the engine"; exit 1; }; done; }
take_all(){ until mkdir $R/ue.gate 2>/dev/null; do kill -0 $(cat $R/ue.gate/pid 2>/dev/null) 2>/dev/null || { rm -f $R/ue.gate/pid; rmdir $R/ue.gate 2>/dev/null; }; sleep 1; done; echo $$ > $R/ue.gate/pid; GATE=1; until _try 1; do sleep 1; done; until _try 2; do sleep 1; done; }
