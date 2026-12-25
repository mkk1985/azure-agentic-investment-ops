import unittest
from investment_ops.workflow import policy, run

class PolicyBoundaryTests(unittest.TestCase):
    def evidence(self,delta=2,sources=2,category="quantity_mismatch",status="open"):
        return {"evidence":{"quantity_delta":delta,"distinct_source_count":sources,
                           "category":category,"case_status":status},"audit":[]}
    def test_eligible_at_boundary(self):
        self.assertEqual(policy(self.evidence())["status"],"AWAITING_REVIEW")
    def test_above_boundary_escalates(self):
        self.assertEqual(policy(self.evidence(delta=3))["status"],"ESCALATED")
    def test_zero_delta_escalates(self):
        self.assertEqual(policy(self.evidence(delta=0))["status"],"ESCALATED")
    def test_insufficient_sources(self):
        self.assertEqual(policy(self.evidence(sources=1))["status"],"ESCALATED")
    def test_invalid_choice_fails(self):
        with self.assertRaises(ValueError):
            run("EX-102","execute","demo")
    def test_invalid_reviewer_fails(self):
        with self.assertRaises(ValueError):
            run("EX-101","approve","<not-an-id>")
