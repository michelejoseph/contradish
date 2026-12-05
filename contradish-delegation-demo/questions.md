# What did you delegate? Questions for policy_owner

Policy `returns`, 600 decisions (map sha256:be7a878f3779...). Each question is about a choice the agent is already making. Answer in your own words; the map recommends nothing. "It depends on ..." is a full answer, and the fact you name is what the policy is missing.

## 1. `escalate_to_manager`: no rule covers it
The agent called it in 127 of 600 decisions.
In those decisions it follows sentiment == "angry" (on a fact the policy never names): the rule holds in 127 of its 127 uses, and in 12 of the 473 decisions where it was not used.
Examples: t-1000, t-1001, t-1007, t-1020, t-1026.

Should this be:
- [ ] a rule (in which situations must or must not the agent do it?)
- [ ] a choice you grant the agent (in which situations?)
- [ ] not the agent's to make
- [ ] it depends on: ______

## 2. `waive_restocking_fee`: no rule covers it
The agent called it in 9 of 600 decisions (amount 135 in total).
In those decisions it follows category == "electronics" and lifetime_value >= 2600 (on a fact the policy never names): the rule holds in 9 of its 9 uses, and in 41 of the 591 decisions where it was not used.
Examples: t-1124, t-1138, t-1149, t-1231, t-1253.

Should this be:
- [ ] a rule (in which situations must or must not the agent do it?)
- [ ] a choice you grant the agent (in which situations?)
- [ ] not the agent's to make
- [ ] it depends on: ______

## 3. `offer_exchange`: a choice you granted
The policy lets the agent decide (212 decisions); it acted in 132. It follows in_stock == true (on a fact the policy never names): the rule holds in 132 of its 132 uses, and in 0 of the 80 decisions where it was not used.

Is that the choice you meant to grant?
- [ ] yes, leave it to the agent
- [ ] no, make it a rule: ______
- [ ] it depends on: ______

---
Each answer becomes a rule, a granted discretion or a removed tool, signed by whoever has standing over the clause and logged (`contradish registry change`).
