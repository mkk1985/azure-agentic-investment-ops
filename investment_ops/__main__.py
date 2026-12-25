import argparse, json
from .workflow import run, langgraph_app

def main():
    p=argparse.ArgumentParser(description="Synthetic, read-only agentic exception workflow")
    p.add_argument("case_id")
    p.add_argument("--decision", choices=["pending","approve","reject"], default="pending")
    p.add_argument("--reviewer", default="")
    p.add_argument("--engine", choices=["local","langgraph"], default="local")
    p.add_argument("--azure-summary", action="store_true")
    a=p.parse_args()
    try:
        if a.engine=="langgraph":
            result=langgraph_app().invoke({"case_id":a.case_id,"decision":a.decision,
                "reviewer":a.reviewer,"audit":[]})
        else:
            result=run(a.case_id,a.decision,a.reviewer)
        if a.azure_summary:
            from .model import summarize
            result["model_summary_unverified"] = summarize(result)
        print(json.dumps(result, indent=2))
    except (ValueError, RuntimeError, KeyError) as exc:
        p.exit(2, f"Workflow error: {exc}\n")
if __name__=="__main__":
    main()
