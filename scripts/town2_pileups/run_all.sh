#!/bin/bash
# 추돌 더미 물리를 4개씩 나눠 한꺼번에: bash scripts/town2_pileups/run_all.sh <시드 수> [이름,이름 ...묶음]
S=${1:-8}; shift
G=("$@"); [ ${#G[@]} -eq 0 ] && G=("W1,O7,H4,P1,L2c,N3,R2" "R1,N2,H1,H2,H3,H5,L1c,S1" "N1,L1a,E1,A1,O2,H6,W2,O3" "L1b,L2a,O1,O4,O5,O6,L2b,H7,H8")
N=$(echo "${G[*]}" | tr ', ' '\n\n' | grep -c .)
for g in "${G[@]}"; do D:/blender.exe -b --factory-startup --python D:/god/scripts/town2_pileups/sim.py -- $g $S 2>&1 | grep --line-buffered -E "^SIM|^FAIL|Error|line [0-9]" & done | tee "$PILE_LOG" | python D:/god/scripts/progress.py pipe "추돌 더미 물리" --total $N --match "^SIM (\S+)"
