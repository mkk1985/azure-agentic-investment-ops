import importlib.util
import unittest
from investment_ops.workflow import run, langgraph_app

class WorkflowTests(unittest.TestCase):
    def test_pending(self):
        out=run("EX-101")
        self.assertEqual(out["status"],"AWAITING_REVIEW")
    def test_approve_is_draft_only(self):
        out=run("EX-101","approve","synthetic-reviewer")
        self.assertEqual(out["status"],"RECOMMENDATION_READY")
        self.assertIn("no external write",out["audit"][-1]["outcome"])
    def test_approval_does_not_bypass_policy(self):
        out=run("EX-102","approve","synthetic-reviewer")
        self.assertEqual(out["status"],"ESCALATED")
        self.assertNotIn("review",[x["stage"] for x in out["audit"]])
    def test_rejection(self):
        self.assertEqual(run("EX-101","reject","synthetic-reviewer")["status"],"REJECTED")
    def test_requires_reviewer(self):
        with self.assertRaises(ValueError):
            run("EX-101","approve","")
    def test_wrong_category_escalates(self):
        self.assertEqual(run("EX-103")["status"],"ESCALATED")
    def test_closed_case_escalates(self):
        self.assertEqual(run("EX-104")["status"],"ESCALATED")
    def test_unknown_case(self):
        with self.assertRaises(ValueError):
            run("EX-404")

@unittest.skipIf(importlib.util.find_spec("langgraph") is None,"Optional LangGraph extra not installed")
class GraphTests(unittest.TestCase):
    def test_graph_matches_local_engine(self):
        for case,decision in [("EX-101","pending"),("EX-101","approve"),("EX-102","approve")]:
            state={"case_id":case,"decision":decision,"reviewer":"demo","audit":[]}
            out=langgraph_app().invoke(state)
            self.assertEqual(out,run(case,decision,"demo"))
