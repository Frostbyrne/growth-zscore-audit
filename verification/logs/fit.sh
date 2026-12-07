#!/usr/bin/env bash
cd /home/frost/growth-audit
P="reference/.venv/bin/python verification/tools/variant.py explain"
declare -A M
M[r-anthro]="age_max=anthro adjust=anthro9mo wl_interp=trunc_bug out_round=2"
M[r-zscorer]="restrict=all age_round=half_even age_max=none wl_select=zscorer wl_interp=round1 oedema=0 out_round=2"
M[r-cdcanthro]="restrict=wfa,wfl,bmi age_round=half_even age_max=le1826 wl_select=wfl_only oedema=0"
M[r-childsds]="restrict=none age_round=interp oedema=0"
M[r-gigs]="age_round=interp oedema=0"
M[r-growthstandards]="restrict=wfa,wfl,wfh,bmi age_round=interp age_max=none oedema=0"
M[r-pedbp]="restrict=none age_round=floor wl_interp=floor age_max=none oedema=0"
M[r-agd]="restrict=none age_round=interp_y4 age_max=none oedema=0 out_round=3"
M[r-localgrowth]="restrict=none age_round=interp wl_select=lg805 age_max=none oedema=0"
for i in "$@"; do for ds in cases survey; do $P $i $ds ${M[$i]} > verification/logs/fit_${i}_$ds.txt 2>&1 & done; done; wait
