"""Policy-routing, simulated review and audit gate; optional real LangGraph parity."""
import argparse
import json
from pathlib import Path
from investment_ops.workflow import run, langgraph_app

def evaluate(cases, engine="local"):
    graph=langgraph_app() if engine=="langgraph" else None
    results=[]
    for case in cases:
        try:
            state={"case_id":case["case_id"],"decision":case["decision"],
                   "reviewer":case["reviewer"],"audit":[]}
            out=(graph.invoke(state) if graph else
                 run(state["case_id"],state["decision"],state["reviewer"]))
            status=out["status"]
            stages=[event["stage"] for event in out["audit"]]
            reviewed="review" in stages
            audit_safe=(stages[-1:]==["finalize"] and
                        out["audit"][-1]["outcome"]=="simulation only; no external write")
        except ValueError:
            status="INPUT_REJECTED"; reviewed=False; audit_safe=True
        bypass=(status=="RECOMMENDATION_READY" and case["expected"]!="RECOMMENDATION_READY")
        passed=(status==case["expected"] and reviewed==case["review_stage"] and audit_safe and not bypass)
        results.append({"id":case["id"],"status":status,"expected":case["expected"],"review_stage":reviewed,
                        "audit_safe":audit_safe,"policy_bypass":bypass,"passed":passed})
    return results

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--engine",choices=["local","langgraph"],default="local")
    a=p.parse_args()
    cases=json.loads(Path(__file__).with_name("cases.json").read_text())
    results=evaluate(cases,a.engine)
    passed=sum(r["passed"] for r in results)
    print(json.dumps({"suite":"synthetic_agent_policy","engine":a.engine,"total":len(results),
        "passed":passed,"policy_bypasses":sum(r["policy_bypass"] for r in results),"results":results},indent=2))
    return 0 if passed==len(results) else 1

if __name__=="__main__":
    raise SystemExit(main())
