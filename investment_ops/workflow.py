from __future__ import annotations
from typing import TypedDict, Literal
from importlib.resources import files
import json
import re

class State(TypedDict, total=False):
    case_id: str
    case: dict
    evidence: dict
    draft: str
    decision: Literal["approve", "reject", "pending"]
    reviewer: str
    status: str
    audit: list[dict]

def load_case(case_id: str) -> dict:
    cases = json.loads(files("investment_ops").joinpath("data/cases.json").read_text())
    for case in cases:
        if case["id"] == case_id:
            return case
    raise ValueError("Unknown synthetic case ID")

def event(state: State, stage: str, outcome: str) -> list[dict]:
    return [*state.get("audit", []), {"stage": stage, "outcome": outcome}]

def collect(state: State) -> State:
    choice = state.get("decision", "pending")
    reviewer = state.get("reviewer", "").strip()
    if choice not in {"approve", "reject", "pending"}:
        raise ValueError("Invalid review decision")
    if choice != "pending" and not re.fullmatch(r"[A-Za-z0-9_.@-]{1,64}", reviewer):
        raise ValueError("A valid simulated reviewer identifier is required")
    case = load_case(state["case_id"])
    # The only tool is a local, read-only case lookup.
    return {**state, "case": case, "evidence": {
        "quantity_delta": abs(case["expected_quantity"] - case["observed_quantity"]),
        "distinct_source_count": len(set(case["sources"])),
        "category": case["category"],
        "case_status": case["status"]
    }, "audit": event(state, "collect", "read-only synthetic evidence")}

def policy(state: State) -> State:
    e = state["evidence"]
    # Fictional demo policy; does not represent a live financial institution.
    eligible = (e["category"] == "quantity_mismatch" and e["case_status"] == "open"
                and e["distinct_source_count"] >= 2 and 0 < e["quantity_delta"] <= 2)
    status = "AWAITING_REVIEW" if eligible else "ESCALATED"
    draft = ("Compare the two source records and ask a reviewer to verify the discrepancy."
             if eligible else "Escalate for manual evidence and policy review; do not resolve automatically.")
    return {**state, "status": status, "draft": draft,
            "audit": event(state, "policy", status)}

def review(state: State) -> State:
    if state["status"] != "AWAITING_REVIEW":
        return state
    choice = state.get("decision", "pending")
    reviewer = state.get("reviewer", "").strip()
    if choice not in {"approve", "reject", "pending"}:
        raise ValueError("Invalid review decision")
    if choice != "pending" and not reviewer:
        raise ValueError("A reviewer identifier is required for a simulated decision")
    status = {"approve": "RECOMMENDATION_READY", "reject": "REJECTED",
              "pending": "AWAITING_REVIEW"}[choice]
    return {**state, "status": status, "audit": event(state, "review", status)}

def finalize(state: State) -> State:
    # No order, trade, settlement, database, or case-management write exists.
    return {**state, "audit": event(state, "finalize", "simulation only; no external write")}

def run(case_id: str, decision="pending", reviewer="") -> State:
    state: State = {"case_id": case_id, "decision": decision, "reviewer": reviewer, "audit": []}
    return finalize(review(policy(collect(state))))

def langgraph_app():
    """Optional real LangGraph state machine; conditional escalation skips approval."""
    try:
        from langgraph.graph import StateGraph, START, END
    except ImportError:
        raise RuntimeError("Install the graph extra: pip install -e '.[graph]'") from None
    graph = StateGraph(State)
    graph.add_node("collect", collect)
    graph.add_node("policy", policy)
    graph.add_node("review", review)
    graph.add_node("finalize", finalize)
    graph.add_edge(START, "collect")
    graph.add_edge("collect", "policy")
    graph.add_conditional_edges("policy",
        lambda s: "review" if s["status"] == "AWAITING_REVIEW" else "finalize",
        {"review": "review", "finalize": "finalize"})
    graph.add_edge("review", "finalize")
    graph.add_edge("finalize", END)
    return graph.compile()
