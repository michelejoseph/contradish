for fam in cyclic layered; do for n in 50 100 200 400; do for fb in "3 8" "6 20"; do
  set -- $fb
  if [ "$fam" = cyclic ] && [ $n -eq 50 ]; then continue; fi
  out=$(timeout 60 python3 bdd_case.py $fam $n $1 $2 2>/dev/null | tail -1)
  if echo "$out" | grep -q bdd_ok; then echo "$out"; else echo "{\"family\": \"$fam\", \"n\": $n, \"fanin\": $1, \"budget\": $2, \"bdd_ok\": false, \"bdd_s\": \">60\", \"knuth\": $out}"; fi
done; done; done
