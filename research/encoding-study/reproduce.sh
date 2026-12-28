#!/usr/bin/env bash
# Regenerates every result in results/ and simulated/ from the code in this folder (about 2 hours on 2 cores).
# Each command is deterministic given its seed. Run from this folder: bash reproduce.sh
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p results simulated

{ python3 -I generate.py --check-ids 600; python3 -I allocate.py --check; } | tee results/self_checks.txt
python3 -I test_service.py > /dev/null                              # -> results/service_test.txt
python3 -I test_integrity.py > /dev/null                            # -> results/integrity_test.txt (v1.2.1 regressions)
python3 -I allocate.py --audit > /dev/null                          # -> results/allocation_audit.txt
rm -rf materials/example_plans && python3 -I generate.py --out materials/example_plans --n 2 --example > /dev/null
python3 -I simulate.py datasets --out simulated | tee results/datasets.txt
python3 -I invariant_audit.py > /dev/null                           # -> results/invariant_audit.txt (uses simulated/)

STRESS="null,impaired_learning,format_dependency,capability_loss,exposure_interference"
# core 1: pilot rules (v1 and v0), base model at 100 per arm, three stress models
(
  python3 -I simulate.py pilot-oc --reps 1000 --out results/oc_pilot.json > results/oc_pilot.log 2>&1
  python3 -I simulate.py oc --reps 1000 --n 100 --out results/oc_main_n100.json > results/oc_main_n100.log 2>&1
  for m in heterogeneous ceiling correlated; do
    python3 -I simulate.py oc --reps 300 --n 100 --model $m --scenarios $STRESS \
      --out results/oc_stress_${m}.json > results/oc_stress_${m}.log 2>&1
  done
) &
# core 2: base model at 150 per arm, attrition and missing-not-at-random models
(
  python3 -I simulate.py oc --reps 400 --n 150 --out results/oc_main_n150.json > results/oc_main_n150.log 2>&1
  for m in differential_attrition mnar_against mnar_toward; do
    python3 -I simulate.py oc --reps 300 --n 100 --model $m --scenarios $STRESS \
      --out results/oc_stress_${m}.json > results/oc_stress_${m}.log 2>&1
  done
) &
wait
python3 -I summarize.py > results/SUMMARY.md
python3 -I costs.py > results/costs.txt
echo done
