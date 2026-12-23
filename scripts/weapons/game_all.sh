# 열다섯 자루를 차례로 굽기: bash game_all.sh [빼고 할 견본 이름…]   (한 번에 하나, 메모리 때문)
cd "$(dirname "$0")"; L="one_rapier 5 frostwing_rapier_legendary rap5
one_ember 6 cinderbrand_legendary em6
sword_axe 1 battle_axe_common axe1
sword_axe 2 battle_axe_uncommon axe2
sword_axe 4 battle_axe_rare axe4
sword_axe 5 battle_axe_epic axe5
sword_axe 6 battle_axe_legendary axe6
one_rapier 1 frostwing_rapier_common rap1
one_rapier 2 frostwing_rapier_uncommon rap2
one_rapier 3 frostwing_rapier_rare rap3
one_rapier 4 frostwing_rapier_epic rap4
one_ember 1 cinderbrand_common em1
one_ember 3 cinderbrand_uncommon em3
one_ember 4 cinderbrand_rare em4
one_ember 5 cinderbrand_epic em5"
echo "$L" | while read -r a b c d; do case " $* " in *" $d "*) continue;; esac; echo "== $c"; bash game_one.sh $a $b $c $d < /dev/null; done
