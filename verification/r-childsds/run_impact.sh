#!/usr/bin/env bash
# Regenerates verification/{r-childsds,r-agd,r-localgrowth}/impact.txt
cd "$(dirname "$0")/../.."
P="reference/.venv/bin/python verification/r-childsds/impact.py"
SW='a is not None and 730<a<731'
OT='a is not None and not (730<a<731) and a!=int(a)'
$P r-childsds "norestrict|restrict=none|" "bccg|bccg=1|" "interp_switch|age_round=interp|$SW" "interp_other_nonint|age_round=interp|$OT" "oedema|oedema=0|" > verification/r-childsds/impact.txt 2>&1 &
$P r-agd "norestrict|restrict=none|" "logapprox|logapprox=1|" "dec3|out_round=3|" "interp_y4_switch|age_round=interp_y4|$SW" "interp_y4_other|age_round=interp_y4|not ($SW)" "oedema|oedema=0|" > verification/r-agd/impact.txt 2>&1 &
$P r-localgrowth "norestrict|restrict=none|" "lg805|wl_select=lg805|" "interp_switch|age_round=interp|$SW" "interp_other_nonint|age_round=interp|$OT" "oedema|oedema=0|" > verification/r-localgrowth/impact.txt 2>&1 &
wait
