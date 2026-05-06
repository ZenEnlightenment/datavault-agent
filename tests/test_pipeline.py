import unittest

from datavault_agent.agents import PlannerAgent, ValidatorAgent
from datavault_agent.domain import load_domain_profile
from datavault_agent.pipeline import run_pipeline
from scripts.init_demo_db import main as init_demo_db


class DataVaultPipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_demo_db()

    def test_pipeline_generates_grounded_sql_for_region_revenue(self):
        result = run_pipeline("统计本月各区域销售额和同比变化")

        self.assertEqual(result["intent"]["metrics"], ["revenue"])
        self.assertEqual(result["intent"]["dimensions"], ["region"])
        self.assertIn("FROM mart_sales_orders", result["sql"])
        self.assertIn("SUM(gmv) AS revenue", result["sql"])
        self.assertIn("region_name AS region", result["sql"])
        self.assertIs(result["validation"]["ok"], True)
        self.assertGreater(len(result["rows"]), 0)
        self.assertIn("trace", result)
        self.assertGreater(result["trace"]["estimated_total_tokens"], 0)

    def test_planner_defaults_to_revenue_when_metric_is_implicit(self):
        intent = PlannerAgent().plan("看一下本月各区域表现")

        self.assertEqual(intent.metrics, ["revenue"])
        self.assertEqual(intent.dimensions, ["region"])

    def test_validator_rejects_unsafe_sql(self):
        profile = load_domain_profile()
        validator = ValidatorAgent()

        class SpecProxy:
            table = profile.table
            date_column = profile.date_column

        result = validator.validate("DROP TABLE mart_sales_orders;", SpecProxy())

        self.assertIs(result.ok, False)
        self.assertTrue(
            any("Forbidden SQL keyword" in message for message in result.messages)
        )


if __name__ == "__main__":
    unittest.main()
