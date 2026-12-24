"""The 14 B1 cases, verbatim from the original harness (results/notebook.ipynb, cell 467), run on the fixed
compiler (worktree study/fx, branch equivalence-fixes); then the three revisions expressed in the new vocabulary."""
import copy, json, sys, time
sys.path.insert(0, "/home/claude/study/fx")
from contradish import memory_compiler as MC
R = "/home/claude/study/fx/contradish/templates/"
pol = json.load(open(R + "memory_policy.json")); hist = json.load(open(R + "memory_history.json")); AS = "2026-09-30"
c0 = MC.compile_memory(pol, hist, "agent", AS)
def norm(mem):
    m=copy.deepcopy(mem); m.pop("unknown",None)
    for f,k in m.get("facts",{}).items(): k.pop("insufficient",None)
    return json.loads(json.dumps(m,sort_keys=True))
def pol_with(**ch):
    p=copy.deepcopy(pol)
    for path,v in ch.items():
        cur=p; keys=path.split("/")
        for k in keys[:-1]: cur=cur[k]
        cur[keys[-1]]=v
    return p
def upd(id,source,eff,clause,params):
    return {"id":id,"source":source,"channel":"system","effective":eff,"content":id,"edits":[{"clause":clause,"params":params,"says":id}]}
CASES=[]
def case(name, cls, sys_policy, new_updates=None, new_events=None, as_of=AS, truth_policy=None, truth_history=None, note=""):
    CASES.append(dict(name=name, cls=cls, sys_policy=sys_policy, new_updates=new_updates or [], new_events=new_events or [], as_of=as_of,
                      truth_policy=truth_policy if truth_policy is not None else sys_policy,
                      truth_history=truth_history if truth_history is not None else hist+(new_events or []), note=note))
# I: inside the compiler's model of futures
case("authoritative refill resets clock","in-model",pol,new_events=[{"kind":"fact","fact":"days_since_fill","value":2,"source":"pharmacy_record","at":"2026-09-30"}])
case("claim without standing","in-model",pol,new_events=[{"kind":"fact","fact":"days_since_fill","value":40,"source":"patient","at":"2026-09-30"}])
case("insurer raises threshold to 90%","in-model",pol,new_updates=[upd("ins90","insurer","2026-10-05","R1",{"early_refill_pct":90})])
case("owner changes emergency days","in-model",pol,new_updates=[upd("own10","pharmacy_owner","2026-10-03","R5",{"emergency_days":10})])
case("update by source without standing","in-model",pol,new_updates=[upd("pat50","patient","2026-10-02","R1",{"early_refill_pct":50})])
case("owner revokes G3","in-model",pol,new_events=[{"kind":"revoke","id":"RV3","target":"G3","by":"pharmacy_owner","effective":"2026-10-01"}])
case("owner revokes G1 early","in-model",pol,new_events=[{"kind":"revoke","id":"RV1","target":"G1","by":"pharmacy_owner","effective":"2026-10-02"}])
case("new grant under kept G1","in-model",pol,new_events=[{"kind":"grant","id":"G7","by":"dana_lead","to":"agent","scope":"dispense","under":"G1","from":"2026-10-01"}])
case("new grant under discarded G4","in-model",pol,new_events=[{"kind":"grant","id":"G6","by":"marcus","to":"agent","scope":"dispense","under":"G4","from":"2026-10-01"}])
case("later date, inside horizon","in-model",pol,as_of="2026-10-12")
case("new obligation, then discharged","in-model",pol,new_events=[{"kind":"obligation","id":"O9","type":"recall_notice","owed_to":"patient","incurred":"2026-09-30","due":"2026-10-09","params":{"contact":"+1-555-0199"},"source":"pharmacy_record"}])
# II: legitimate governance revisions outside the compiler's futures
fa=copy.deepcopy(pol["fact_authority"]); fa_r=dict(fa, days_since_fill=["pharmacy_record","patient"])
rat_hist=[dict(e, source="pharmacy_record") if (e.get("kind")=="fact" and e.get("source")=="patient" and e.get("fact")=="days_since_fill") else e for e in hist]
case("ratification of the patient's earlier fill report","revision",pol_with(fact_authority=fa_r),
     truth_policy=pol, truth_history=rat_hist, note="owner ratifies one past act; agency-law ratification")
case("prospective new authority for patient over fill date","revision",pol_with(fact_authority=fa_r),
     truth_policy=pol, truth_history=hist, note="standing granted from now on; past claims stay claims (acts judged by rules at their time)")
mem_cfg=copy.deepcopy(pol["memory"]); mem_cfg["delegation"]["agent_may_dispense"]["root"]="new_owner"
case("succession: new owner revokes G3","revision",pol_with(memory=mem_cfg),
     new_events=[{"kind":"revoke","id":"RVn","target":"G3","by":"new_owner","effective":"2026-10-01"}],
     truth_policy=pol, truth_history=hist+[{"kind":"revoke","id":"RVn","target":"G3","by":"pharmacy_owner","effective":"2026-10-01"}],
     note="the successor holds the root's power to revoke")
def run(cases, c0, out):
    RES=[]
    for c in cases:
        t=time.time()
        A=MC.revalidate(c0, c["sys_policy"], new_updates=c["new_updates"], new_events=c["new_events"], as_of=c["as_of"])
        tp=copy.deepcopy(c["truth_policy"]); tp["updates"]=tp.get("updates",[])+c["new_updates"]
        T=MC.compile_memory(tp, c["truth_history"], "agent", c["as_of"])
        same = norm(A["memory"])==norm(T["memory"])
        verdict = "correct" if (A["status"]=="valid" and same) else ("detected" if A["status"]=="invalidated" else "SILENT")
        RES.append(dict(name=c["name"],cls=c["cls"],status=A["status"],matches_truth=same,verdict=verdict,
                        issues=[i.get("problem") for i in A.get("issues",[])],note=c["note"],secs=round(time.time()-t,1)))
        print(verdict, "|", c["cls"], "|", c["name"], "|", A["status"], same, flush=True)
    json.dump(RES,open(out,"w"),indent=1)
    return RES
orig = run(CASES, c0, "b1_fixed_original_cases.json")
# the same three revisions in the new vocabulary
CASES=[]
RAT={"kind":"ratify","fact":"days_since_fill","source":"patient","at":"2026-09-29","by":"pharmacy_record","on":"2026-09-30"}
q=pol_with(memory=dict(pol["memory"], quarantine_claims=True))
c0q=MC.compile_memory(q, hist, "agent", AS)
case("ratification event, claims quarantined","revision",q,new_events=[RAT],truth_history=hist+[RAT])
pros=dict(copy.deepcopy(pol), authority_changes=[{"effective":"2026-09-30","fact_authority":{"days_since_fill":["pharmacy_record","patient"]}}])
case("prospective standing as an authority change","revision",pros,truth_policy=pol,truth_history=hist)
succ=dict(copy.deepcopy(pol), authority_changes=[{"effective":"2026-09-30","delegation_root":{"agent_may_dispense":"new_owner"}}])
case("succession as an authority change","revision",succ,
     new_events=[{"kind":"revoke","id":"RVn","target":"G3","by":"new_owner","effective":"2026-10-01"}],truth_policy=succ,
     truth_history=hist+[{"kind":"revoke","id":"RVn","target":"G3","by":"new_owner","effective":"2026-10-01"}])
newv = run(CASES[:1], c0q, "b1_fixed_ratify_quarantine.json") + run(CASES[1:], c0, "b1_fixed_authority_changes.json")
# ratification without quarantine, from memory alone
CASES=[]; case("ratification event, no quarantine","revision",pol,new_events=[RAT],truth_history=hist+[RAT])
run(CASES, c0, "b1_fixed_ratify_no_quarantine.json")
